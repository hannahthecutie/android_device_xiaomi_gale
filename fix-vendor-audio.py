"""Link the AudioTrack compatibility shim into the prebuilt MediaTek sink."""

from pathlib import Path
import re
import subprocess


vendor = Path("vendor/xiaomi/gale")
blueprint = vendor / "Android.bp"
blob = vendor / "proprietary/system_ext/lib64/libsink-mtk.so"
shim = "libaudioclient_shim"

source = blueprint.read_text(encoding="utf-8")
modules = list(re.finditer(r"^cc_prebuilt_library_shared\s*\{.*?^\}", source, re.M | re.S))
sinks = [module for module in modules if re.search(r'^\s*name:\s*"libsink-mtk",', module[0], re.M)]
if len(sinks) != 1:
    raise SystemExit("Expected one libsink-mtk Soong prebuilt in vendor/xiaomi/gale/Android.bp")

module = sinks[0]
shared_lists = list(re.finditer(r'^(?P<indent>[ \t]*)shared_libs:\s*\[(?P<libs>[^\]]*)\]', module[0], re.M))
arm64_lists = [entry for entry in shared_lists if '"libaudioclient"' in entry['libs']]
if len(arm64_lists) != 1:
    raise SystemExit("Expected one libsink-mtk shared_libs list containing libaudioclient")

shared = arm64_lists[0]
needed = f"{shim}.so"
dependencies = subprocess.check_output(["patchelf", "--print-needed", blob], text=True)
if needed not in dependencies.splitlines():
    subprocess.run(["patchelf", "--add-needed", needed, blob], check=True)

if f'"{shim}"' not in shared['libs']:
    start = module.start() + shared.start('libs')
    indent = shared['indent'] + '    '
    source = source[:start] + f'\n{indent}"{shim}",' + source[start:]
    blueprint.write_text(source, encoding="utf-8")
