# fastbootunlocker-LI6

Stupid yet patcher that unlocks entering fastboot with `VOL-` + `PWR` on the LI6 LK version `LI6-15.1.1.123` (and if adapted possibly on other mtk devices)

## Why do this
https://wiki.nura.eco/wiki/Infinix_Hot_30_(infinix-x6831)#How_to_enter_flash_mode

So by default, there is no way to enter fastboot using VOL- + PWR.

## Add it to your LK!

```bash
python3 fastbootunlocker.py [input] [output] [--vol-minus-code 0|1]
```

| Argument | Default | Description |
|---|---|---|
| `input` | `lk.img` | Source |
| `output` | `out/lk_unlocked.img` | Patched image |
| `--vol-minus-code` | `1` | Key code of the `VOL-` button (`0` or `1`) |

But don't do it! I take no responsibility for the dumpster fire this will *likely* cause. 

## Example output

```
input      : lk.img
output     : out/lk_unlocked.img
vol- code  : 1
entry      : 0xa844  e0031f2a -> 3dd7ff17  (b 0x50F00338)
cave       : 0x538  52 bytes
size       : 12345678 (unchanged)
sha256     : <sha256 of the result>
changed    : 56 bytes in 2 ranges:
  file[0x538..0x56c)  52 bytes
  file[0xa844..0xa848)  4 bytes
ok
```

The `entry` line shows the original word found at `0xA844` and the word written in its place.

## Pop a fastboot mode?
```sh
$ fastboot flash lk lk_unlocked.img
Sending 'lk_b' (4096 KB)                           OKAY [  0.097s]
Writing 'lk_b'                                     OKAY [  0.027s]
Finished. Total time: 0.126s

$ fastboot reboot
Rebooting                                          OKAY [  0.001s]
Finished. Total time: 0.051s

$ fastboot devices
X5X1X2X4XWY0X616	 fastboot                 # <--- entered fastboot via vol- + pwr

$
```

## License
fastbootunlocker-LI6 is released into the public domain under the [Unlicense](LICENSE).

<!-- This document is inspired by https://git.zx2c4.com/kernel-assisted-superuser/about/ -->