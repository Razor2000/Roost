# RC radio control

Two options:

- **Hitec HFS-R01 UART receiver:** Hitec's own part, listed under "Radio Control" on
  robonova.com. It connects to the serial ERX/ETX port.
- **Any ordinary RC receiver with 4+ channels**, on the AD ports, per Hitec support.

With a receiver on the AD ports, read each channel with `RCIN()`:

```basic
RC1 = RCIN(0)
RC2 = RCIN(1)
RC3 = RCIN(2)
RC4 = RCIN(3)
IF RC2 < 160 AND RC2 > 30 THEN GOSUB move_forward
```

## Sources

- [Hitec support: Using RC Receiver (archived)](https://web.archive.org/web/2009/http://www.robonova.de/store/support/index.php?_m=knowledgebase&_a=viewarticle&kbarticleid=3)
- [Hitec RoboNova product page, 2007 (archived)](https://web.archive.org/web/2007/http://www.robonova.com/manager/product.php)
- roboBASIC command manual (CD1), `RCIN()`

## Files

- `RC Template (20060713).bas`: complete roboBASIC template for a 4-channel RC transmitter and
  receiver.
- `RC template notes.pdf`: its 20-page wiring and setup notes.

Both from [sc-robonova-archive](https://github.com/sherckuith/sc-robonova-archive) `23_rc_template`.
