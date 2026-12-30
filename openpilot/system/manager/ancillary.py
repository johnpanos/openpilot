"""Optional manager processes: if one dies, openpilot keeps driving (selfdrived does not raise processNotRunning)."""
ANCILLARY_PROCESSES = frozenset({"extstoraged", "eventmarkerd", "companiond"})
