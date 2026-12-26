# Security

## Report a problem

Please don't open a public issue for a security problem. Use
[private vulnerability reporting](https://github.com/DannyTheVito/oui-spy-unified-blue/security/advisories/new)
instead.

Include the version, the board or phone, what happens, and how to reproduce it.
Leave out scan logs, locations and other people's device addresses.

This is an unofficial continuation maintained in spare time. Only the latest
version gets fixes, and there is no guaranteed response time. Please don't
report problems with this version to the original authors.

## Known limitations

- **Bluetooth PIN:** new boards use `123456`. Set your own under
  Settings → Node → Firmware → **Bluetooth PIN**.
- **Mesh:** treat it as readable and open to anyone nearby.
  - It starts unencrypted, and a node goes back to unencrypted after a restart.
  - Turning on encryption sends the key over the air unencrypted.
  - Nodes accept an invite from any manager without checking who sent it.
- **USB:** a USB flash takes any firmware. Only over-the-air updates are checked
  against the signing key.
