from pathlib import Path
import sys, tempfile, unittest
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

try:
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    from PIL import Image
    import export_native_lightcurves as export
except ImportError:  # plotting dependencies are optional for the quality gate
    export = None


@unittest.skipIf(export is None, 'matplotlib/Pillow not installed')
class OptimizePngTest(unittest.TestCase):
    def render(self, path):
        rng = np.random.default_rng(1)
        hours = rng.uniform(-6, 6, 20000)
        flux = 1 + rng.normal(0, 5e-4, hours.size)
        fig, ax = plt.subplots(figsize=(12, 3))
        ax.plot(hours, flux, '.', color=export.POINT_COLOUR, markersize=1.8, alpha=.4)
        ax.plot(np.linspace(-6, 6, 80), np.ones(80), '.', color=export.MEDIAN_COLOUR, markersize=4)
        ax.axvspan(-1, 1, color=export.WINDOW_COLOUR, alpha=.12)
        fig.savefig(path, dpi=100)
        plt.close(fig)

    def test_median_points_keep_their_orange_colour(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'curve.png'
            self.render(path)
            export.optimize_png(path)
            with Image.open(path) as image:
                self.assertEqual(image.mode, 'P')
                self.assertLessEqual(len(image.getcolors()), 64)
                pixels = np.array(image.convert('RGB')).reshape(-1, 3)
            orange = np.all(pixels == (189, 82, 34), axis=1).sum()
            self.assertGreater(orange, 200)


if __name__ == '__main__':
    unittest.main()
