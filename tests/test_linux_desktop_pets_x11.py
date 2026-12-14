"""Exercise the packaged X11 helper's readiness handshake with Xlib doubles."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches/stable-full/0001-stable-full.patch"
HELPER = "apps/desktop/electron/native/pet-overlay-x11.c"
HEADERS = "#include <X11/Xlib.h>\n#include <X11/extensions/shape.h>\n"
XLIB = r"""
#include <X11/Xlib.h>
#include <X11/extensions/shape.h>
#include <assert.h>
#include <dirent.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

static Screen display_token;

DIR *fixture_opendir(const char *name) {
  assert(strcmp(name, "/proc/self/fd") == 0);
  if (strcmp(getenv("X11_SCENARIO"), "fd-directory-unavailable") == 0) {
    errno = ENOENT;
    return NULL;
  }
#ifdef __APPLE__
  return opendir("/dev/fd");
#else
  return opendir(name);
#endif
}
struct dirent *fixture_readdir(DIR *dir) {
  if (strcmp(getenv("X11_SCENARIO"), "fd-read-failure") == 0) {
    errno = EIO;
    return NULL;
  }
  return readdir(dir);
}

static int same_resource(int fd, unsigned long long device, unsigned long long inode) {
  struct stat attributes;
  return fstat(fd, &attributes) == 0 &&
    (unsigned long long)attributes.st_dev == device &&
    (unsigned long long)attributes.st_ino == inode;
}

Display *XOpenDisplay(const char *name) {
  assert(!name);
  const char *inherited = getenv("X11_INHERITED_RESOURCE");
  if (inherited) {
    int low, high;
    unsigned long long device, inode;
    assert(sscanf(inherited, "%d %d %llu %llu", &low, &high, &device, &inode) == 4);
    if (same_resource(low, device, inode) || same_resource(high, device, inode)) {
      fputs("inherited resource reached XOpenDisplay\n", stderr);
      return NULL;
    }
  }
  return (Display *)&display_token;
}
int XCloseDisplay(Display *display) { (void)display; return 0; }
XErrorHandler XSetErrorHandler(XErrorHandler handler) { (void)handler; return NULL; }

Status XGetWindowAttributes(Display *display, Window window, XWindowAttributes *attributes) {
  (void)display;
  assert(window == 100);
  const char *scenario = getenv("X11_SCENARIO");
  attributes->depth = strcmp(scenario, "opaque") == 0 ? 24 : 32;
  return strcmp(scenario, "unreadable") != 0;
}

Status XShapeQueryVersion(Display *display, int *major, int *minor) {
  (void)display;
  *major = *minor = 1;
  return 1;
}
void XShapeCombineRectangles(Display *display, Window window, int kind,
    int x, int y, XRectangle *rects, int count, int op, int ordering) {
  (void)display;
  assert(window == 100 && kind == ShapeInput && x == 0 && y == 0);
  assert(rects && count == 0 && op == ShapeSet && ordering == Unsorted);
}
void XShapeCombineMask(Display *display, Window window, int kind,
    int x, int y, Pixmap bitmap, int op) {
  (void)display; (void)window; (void)kind; (void)x; (void)y; (void)bitmap; (void)op;
  abort();
}
int XSync(Display *display, Bool discard) { (void)display; assert(!discard); return 0; }
"""


class LinuxCharacterX11Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cc = shutil.which("cc")
        if not cc:
            raise unittest.SkipTest("C compiler required for the X11 helper")
        include = Path("/opt/X11/include")
        flags = ["-I", str(include)] if include.is_dir() else []
        probe = subprocess.run(
            [cc, *flags, "-E", "-x", "c", "-"], input=HEADERS,
            text=True, capture_output=True, timeout=20,
        )
        if probe.returncode:
            raise unittest.SkipTest("X11 and Xext development headers required")

        marker = f"diff --git a/{HELPER} b/{HELPER}\n"
        section = PATCH.read_text(encoding="utf-8").split(marker, 1)[1]
        section = section.partition("\ndiff --git ")[0]
        source = "\n".join(line[1:] for line in section.splitlines()
                           if line.startswith("+") and not line.startswith("+++ "))
        _td1 = tempfile.TemporaryDirectory()
        cls.addClassCleanup(_td1.cleanup)
        scratch = Path(_td1.name)
        helper, shim = scratch / "helper.c", scratch / "xlib.c"
        helper.write_text(source + "\n", encoding="utf-8")
        shim.write_text(XLIB, encoding="utf-8")
        cls.binary = scratch / "pet-overlay-x11"
        helper_object = scratch / "helper.o"
        compile_flags = [cc, *flags, "-std=c11", "-Wall", "-Wextra", "-Werror"]
        subprocess.run(
            [*compile_flags, "-Dopendir=fixture_opendir", "-Dreaddir=fixture_readdir",
             "-c", str(helper), "-o", str(helper_object)],
            check=True, timeout=30,
        )
        subprocess.run(
            [*compile_flags, str(helper_object), str(shim), "-o", str(cls.binary)],
            check=True, timeout=30,
        )

    def run_helper(self, scenario, pass_fds=(), **environment):
        return subprocess.run(
            [str(self.binary), "100"], input="0\n",
            env={"X11_SCENARIO": scenario, **environment},
            text=True, capture_output=True, timeout=5, pass_fds=pass_fds,
        )

    def test_depth_32_window_acknowledges_input(self):
        result = self.run_helper("depth-32")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "ok\nok\n")

    def test_unusable_window_never_acknowledges_readiness(self):
        for scenario in ("unreadable", "opaque"):
            with self.subTest(scenario=scenario):
                result = self.run_helper(scenario)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, "")

    def test_inherited_resource_is_closed_before_x11_without_losing_stdio(self):
        import fcntl
        import os

        with tempfile.TemporaryFile() as resource:
            low = resource.fileno()
            high = fcntl.fcntl(low, fcntl.F_DUPFD, 127)
            try:
                identity = os.fstat(low)
                result = self.run_helper(
                    "depth-32", (low, high),
                    X11_INHERITED_RESOURCE=f"{low} {high} {identity.st_dev} {identity.st_ino}",
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, "ok\nok\n")
                self.assertEqual(os.fstat(high).st_ino, identity.st_ino)
            finally:
                os.close(high)

    def test_unavailable_descriptor_listing_stops_before_x11(self):
        for scenario in ("fd-directory-unavailable", "fd-read-failure"):
            with self.subTest(scenario=scenario):
                result = self.run_helper(scenario)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, "")
