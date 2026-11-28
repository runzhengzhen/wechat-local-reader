"""仅在用户批准后运行：复制微信并允许调试副本，保留原版。"""
import argparse
import sys
import plistlib
import struct
import subprocess
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
from wechat_local_reader.config import Config, private_dir


def original_entitlements(source):
    result = subprocess.run(['codesign', '-d', '--entitlements', ':-', str(source)], capture_output=True, check=True)
    try:
        return plistlib.loads(result.stdout)
    except Exception:
        # macOS 15 codesign can reject legacy XML while a valid XML blob remains
        # embedded in the arm64 code signature. Read that signed blob, not a guess.
        data = (source / 'Contents/MacOS/WeChat').read_bytes()
        offset = 0
        if data[:4] == bytes.fromhex('cafebabe'):
            for i in range(struct.unpack_from('>I', data, 4)[0]):
                cpu, _, pos, _, _ = struct.unpack_from('>IIIII', data, 8 + 20 * i)
                if cpu == 0x100000c:
                    offset = pos
                    break
        if data[offset:offset + 4] != bytes.fromhex('cffaedfe'):
            raise ValueError('无法确认 arm64 Mach-O 格式')
        count = struct.unpack_from('<I', data, offset + 16)[0]
        cursor = offset + 32
        for _ in range(count):
            command, size = struct.unpack_from('<II', data, cursor)
            if command == 0x1d:
                pos, length = struct.unpack_from('<II', data, cursor + 8)
                blob = data[offset + pos:offset + pos + length]
                magic, _, n = struct.unpack_from('>III', blob)
                if magic != 0xfade0cc0:
                    raise ValueError('代码签名格式错误')
                for j in range(n):
                    kind, start = struct.unpack_from('>II', blob, 12 + 8 * j)
                    if kind == 5:
                        blob_magic, blob_length = struct.unpack_from('>II', blob, start)
                        if blob_magic != 0xfade7171:
                            raise ValueError('权限 blob 格式错误')
                        return plistlib.loads(blob[start + 8:start + blob_length])
            cursor += size
        raise ValueError('没有找到原始权限；拒绝猜测')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--approved', action='store_true', help='已经取得用户针对微信调试副本的明确许可')
    args = p.parse_args()
    if not args.approved:
        p.error('需要先由用户确认：制作可调试的微信副本，并在首次采集时重启登录。')
    source = Path('/Applications/WeChat.app')
    config = Config.environment()
    private_dir(config.data)
    debug_dir = private_dir(config.data / 'debug-app')
    target = debug_dir / 'WeChat.app'
    if target.exists():
        raise SystemExit('副本已存在，不自动覆盖；请先检查。')
    try:
        ent = original_entitlements(source)
    except Exception:
        raise SystemExit('无法读取原微信 entitlements；停止，未修改任何应用。')
    ent['com.apple.security.get-task-allow'] = True
    for key in ('com.apple.application-identifier', 'com.apple.developer.team-identifier'):
        ent.pop(key, None)
    if not ent.get('com.apple.security.app-sandbox'):
        raise SystemExit('原应用沙箱权限无法确认，停止以避免误用数据目录。')
    target.parent.mkdir(parents=True, mode=0o700)
    entitlement_file = target.parent / 'debug-entitlements.plist'
    entitlement_file.write_bytes(plistlib.dumps(ent))
    entitlement_file.chmod(0o600)
    subprocess.run(['ditto', str(source), str(target)], check=True)
    subprocess.run(['codesign', '--force', '--deep', '--sign', '-', '--entitlements', str(entitlement_file), str(target)], check=True)
    subprocess.run(['codesign', '--verify', '--deep', str(target)], check=True)
    print('调试副本已准备。原版未修改，SIP 未改变。')
    print(target)


if __name__ == '__main__':
    main()
