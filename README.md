# Glasshouse review material

These files support separate reviews against [Glasshouse at 776774b6](https://github.com/rorygallagher2024/glasshouse/commit/776774b6b57649c6368b3020f2c4809cec20a953). They contain simulator captures and offline tests. No TV, soundbar or remote measurements are included.

## Live audio

[Compare the results](compare-audio.py) from two local checkouts with `python3 compare-audio.py /path/to/base /path/to/candidate`. Use the base above and [the live audio change](https://github.com/elforeign/glasshouse/commit/f3dff90d254dcec85db59740a59db56691440ac4), respectively. The script uses temporary files under each checkout's `test` folder. The 90 public results match, with 747 and 360 calls to the cached query helper. The counts do not measure elapsed time or actual bus calls.

## Integration checks

* [Picker adaptation](2116-picker-current-main.patch) based on [Bigdazza18's #2116](https://github.com/rorygallagher2024/glasshouse/pull/2116) at `87bda315`. Apply to the base above. Run `node test/run-all.js remotekeys quickaccess` and `CHECK_JOB=tabs node scripts/check-dashboards.js` in the checkout.
* [Bose conflict resolution](2561-conflict-files.patch) for [G1AC0B's #2561](https://github.com/rorygallagher2024/glasshouse/pull/2561) at `e6b1939a`. Start with the automatic merge of the PR into the base above. Keep the automatically merged files. For `server/deploy.sh` and `server/tvweb.js` only, start from the base version and apply this patch to those files. The rest of the Bose PR is required. Run `python3 scripts/check-drift.py` and `node test/run-all.js volume bose soundbar sonos speakerbar remotekeys`.
* [HA request-options check](check-ha-trust.cjs) for [#2521](https://github.com/rorygallagher2024/glasshouse/pull/2521). Run `node check-ha-trust.cjs /path/to/checkout` in a fresh process for each revision. The check passes on the base above and fails at `9406d1fb`. It inspects the initial request to a mock public endpoint. There is no TLS handshake.
* [MPEG-TS language example](2575-audio-language.patch) following [#2575](https://github.com/rorygallagher2024/glasshouse/pull/2575). This is a policy question for the author. Applying only the test hunk to the base above reproduces the saved language change with `node test/test-iptv-tsaudio.js`. Applying the whole example passes.

## Simulated screens

[Game chart at phone width](game-chart.png) · [Audio Companion signal](signal.png) · [Audio Companion track comparison](compare.png)

The overlay is a catalog concept. These images show synthetic data. No installable artifact is published here.

The patches contain Glasshouse code. See [the upstream license](Glasshouse-LICENSE.txt).
