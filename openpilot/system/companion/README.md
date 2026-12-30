# The phone link

`companiond` serves the comma app over HTTPS on port 5710. It runs parked and driving, at the lowest priority, and is on
the ancillary list: if it dies, openpilot drives on.

| File | What it holds |
|---|---|
| `state.py` | What the comma is doing, and when a copy has to wait |
| `settings_list.py` | Every setting the phone may see, with its lock rule. New settings go here |
| `drives.py` | Finished recordings, checksums, what was copied |
| `pairing.py` | The comma's key, paired phones, the one-time code in the QR code |
| `server.py` | The requests |
| `companiond.py` | The process: reads openpilot's messages, answers the comma's screen |
| `screen.py` | How the screen and the process talk |
| `sim.py` | A simulated comma for a laptop |

No request engages, disengages, steers or sets a speed, and a setting that is not in the list is refused.
Tests: `python -m unittest discover -s openpilot/system/companion/tests -t .`
