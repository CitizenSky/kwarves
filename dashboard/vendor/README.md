# Self-hosted third-party scripts

Unmodified copies, so that loading the page needs no CDN. Loaded by `index.src.html` and `src/state.js`;
`scripts/build-pages.mjs` copies this folder to `dist/vendor`.

| File | Version | License | Source |
|---|---|---|---|
| `lucide-1.96.0.min.js` | 1.96.0 | ISC (`lucide-LICENSE.txt`) | npm `lucide@1.96.0`, `dist/umd/lucide.min.js` |
| `three-0.160.0.min.js` | 0.160.0 | MIT (`three-LICENSE.txt`) | npm `three@0.160.0`, `build/three.min.js` |
| `chart-4.4.7.umd.js` | 4.4.7 | MIT (`chart-LICENSE.txt`) | npm `chart.js@4.4.7`, `dist/chart.umd.js` (already minified) |
| `goatcounter-count-2.7.0.js` | 2.7.0 | ISC (header of the file) | github.com/arp242/goatcounter, tag `v2.7.0`, `public/count.js` |

SHA-256:

```
2812cb8825fdc57469eb2f7bb055e9429244e599920511ee477e828499b632cb  chart-4.4.7.umd.js
030ad75a7c80a04107a9b91f79e4b1572da0a583a80a9b67e111b310da11cbe9  goatcounter-count-2.7.0.js
a8f75b9b5ef0a841c96d71fb911d4bc25030b7d722fee562966278a4d4fd9ba2  lucide-1.96.0.min.js
170c6789f43217c96b3170f4b42fafe135de7f7cd48497a4218f9757ee1d49fa  three-0.160.0.min.js
```

To update: replace the file, put the new version in its name, and adjust the reference, this table and the checksum.
