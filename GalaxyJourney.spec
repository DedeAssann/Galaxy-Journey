# PyInstaller native one-folder build. Run through build_release.py.
from pathlib import Path
import os
import sys
from importlib.metadata import distributions
# PyInstaller imports collected packages during Windows DLL discovery.
# Do not create a real Kivy window in the build process (CI may expose only
# OpenGL 1.1). The actual SDL2 provider is explicitly bundled below.
# This environment setting belongs to PyInstaller, not the frozen executable.
os.environ["KIVY_WINDOW"] = "none"
from kivy.tools.packaging.pyinstaller_hooks import get_deps_minimal, hookspath

root = Path(SPECPATH).resolve()
sys.path.insert(0,str(root))
from journey_art import BACKGROUND_FILES

# Deliberate runtime asset allowlist: no original wallpapers, tutorial code or
# review candidates are copied into the executable distribution.
backgrounds = [root/"assets"/"backgrounds"/name for name in BACKGROUND_FILES.values()]
backgrounds.append(root/"assets"/"backgrounds"/"manifest.json")
datas = [(str(p),"assets/backgrounds") for p in backgrounds]
for filename in ("RELEASE_NOTES.md", "LICENSE", "ASSET_NOTICES.md"):
    datas.append((str(root/filename), "."))
datas.append((str(root/"assets"/"branding"/"icon.png"),"assets/branding"))
for filename in ("beyond-the-horizon.ogg","manifest.json"):
    datas.append((str(root/"assets"/"music"/filename),"assets/music"))

# Retain notices supplied in installed wheel metadata, including native deps.
names = {"kivy","kivy-garden","kivy-deps-angle","kivy-deps-glew","kivy-deps-sdl2",
         "docutils","pygments","requests","filetype","certifi","charset-normalizer",
         "idna","urllib3","pyinstaller","altgraph","pypiwin32","pywin32"}
for distribution in distributions():
    name=distribution.metadata.get("Name","").lower().replace("_","-")
    if name not in names:
        continue
    for file in distribution.files or ():
        if any(part.lower() in ("license","licenses","license.txt","license.md","copying","notice","notice.txt")
               or part.lower().startswith(("license.","copying.","notice.")) for part in file.parts):
            path=distribution.locate_file(file)
            if path.is_file():
                datas.append((str(path),f"THIRD_PARTY_LICENSES/{name}"))

deps = get_deps_minimal(window="sdl2", text="sdl2", audio="sdl2",
                        image=None, exclude_ignored=False, camera=None, video=None,
                        spelling=None, clipboard="dummy")
# Kivy's image providers use the img_ prefix rather than image_.
deps["hiddenimports"] += ["kivy.core.image.img_sdl2","kivy.core.image.img_tex","kivy.core.image.img_dds"]
deps["excludes"] += ["numpy","PIL","yaml","psutil","tkinter","matplotlib","scipy","IPython"]
a = Analysis([str(root/"main.py")], pathex=[str(root)], datas=datas,
             hookspath=hookspath(), runtime_hooks=[], **deps)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="GalaxyJourney",
          debug=False, strip=False, upx=False, console=sys.platform!="win32",
          icon=str(root/"assets"/"branding"/"icon.ico") if sys.platform=="win32" else None)
native = []
if sys.platform=="win32":
    from kivy_deps import sdl2, glew, angle
    native = [Tree(p,typecode="BINARY") for p in sdl2.dep_bins+glew.dep_bins+angle.dep_bins]
coll = COLLECT(exe, a.binaries, a.datas, *native, name="GalaxyJourney",
               strip=False, upx=False)
