# Data and preservation audit

- Allowed MLB2026 games:603 training +1,339 exploration =1,942.
- Protected confirmation:483 games; IDs checked for exclusion, outcomes not accessed by the new screens.
- New raw-pitch input:573,061 permitted records. Opportunity cache:293,591 ordinary calls including zero-bank rows. Positive-bank exploration:188,289 rows/5,707 requests.
- Canonical older cache:273,270 positive-bank opportunities/8,246 requests/4,462 overturns across training+exploration. Different construction; its totals do not define the new screening population.
- Official initiating role is present for all8,246 canonical requests:3,706 batter,4,395 catcher,145 pitcher. Individual attribution is joined by unique game/PA/pitch. Receiver identity is not assumed to be the initiator.
- Game metadata:1,942 rows, all permitted IDs; venue, day/night, temperature, weather/wind and roof fields are available. There are1,239 night/703 day games. Temperature ranges33–103°F. Rain and drizzle each occur in only8 games; detailed wet-weather comparisons are sparse.
- Batter/pitcher age are available; pitcher age is not catcher age. Rest-days data are about95% missing. Umpire and `sv_id` are100% missing. Actual pitch timestamps, pitch-clock countdown and crowd noise are not measured in this cache.
- Cached2025AAA player aggregates are available. The existing one-game raw-feed pilot does not supply a comparable full spatial/time-resolved history. The later bounded feed/AAA/spring pilot did not yield usable saved data; no successful acquisition is asserted.
- **Correction to the preparatory manifest:** `postseason_review_rows:452` actually counts *all nonregular* review rows. By game type: spring S244, exhibition E19, All-Star A2; postseason D80/F41/L37/W29 = **187 review rows in39 postseason games**. Those are challenge-only support counts, not a constructed playoff opportunity sample.
- The initial100-row registry snapshot SHA256 is `eb96189d117f83a1b1a84f352c798228f721136edc65fe131770bdbca9ecfaf7`. It remains unchanged. The final registry is a separate updated view.
- `common.preserve()` compares sizes and nanosecond modification times for2,831 preexisting files outside this package. Source DB and split metadata remain unchanged. A changed file would fail the check; this is not a full content hash of every old file.

The source manifest stores SHA256 values for the split and analysis inputs. The final verification rechecks authorized IDs, joins, source hashes, report numbers and the paired-role coefficient by an independent explicit-dummy least-squares calculation. See [verification results](logs/final_verification.json).
