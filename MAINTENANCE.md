# Profile maintenance

Edit config/profile.json. Colors run from background, surface, border and muted to text and highlight. Edit quests directly. Set projects to a mapping from exact public repository names to short English descriptions. Only nonempty, active originals are eligible. Review descriptions for publication. Edit headings and pixel patterns in scripts/profile.py. The bitmap alphabet supports FLAD.EX only.

Run python scripts/profile.py from the root with Python 3.12. Local mode reads the public calendar HTML. Actions uses GraphQL with the built-in token. Counts include any anonymous contributions GitHub displays publicly. Languages count primary languages by repository. Events cover the public events feed.

Actions → Profile → Run workflow refreshes main. The daily run is at 04:37 UTC. Check run logs on API failures. Existing committed graphics stay available.
