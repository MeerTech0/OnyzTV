import plistlib, sys
p = plistlib.load(open('/tmp/b/ipa_info.plist', 'rb'))
for k in ['CFBundleName','CFBundleDisplayName','CFBundleExecutable','CFBundleIdentifier','CFBundleShortVersionString','CFBundleVersion','MinimumOSVersion']:
    print(k, '=', p.get(k))
