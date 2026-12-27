# T-2946 · Can tag rotation pick the wearer’s coda in a held-out recording block?

[Report](../../theories/failed/wearer-rotation-match.md) · [Plan](plan.md) · [Code](check.py) · [Output](result.txt)

Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. From the repository root download the [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset), motion and [stereo recordings](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be). The [manifest](../stereo-caller-label.sha256) covers all clips, including 1390, which has no paired row here. The script checks each SHA-256. See the [deployment estimates](../behaviour-labels/deployments.csv) for the margin in the plan.

```sh
d=$(mktemp -d)
mkdir -p "$d/S19A" "$d/S06" "$d/S07"
curl -fsSL 'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv' -o "$d/S19A/dswp-2014-2016-retagged-maor-2025.csv"
curl -fsSL 'https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/85d44da1-2cd0-4687-88bf-d35bede7abf4/file_downloaded' -o "$d/S06/sw15_061bprh10.mat"
for i in $(seq 1204 1422)
do
    curl -fsSL --retry 3 "https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/$i.wav" -o "$d/S07/$i.wav" || exit 1
done
python3 -I experiments/wearer-rotation-match/check.py "$d" experiments/stereo-caller-label.sha256
```

Expect 214 measured rows and 50 primary pairs. The first pair section is primary. Each miss line lists the focal and nonfocal physical CSV lines and three credits in rotation, fixed, level order.

[S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture), [S07](../../SOURCES.md#s07-wham-clips) · Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant [2026](https://doi.org/10.1080/09524622.2026.2684665), DSWP retagged table, separate dataset terms unclear. Ellen Jacobs et al., DSWP, [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Orr Paradise et al., [WhAM](https://arxiv.org/abs/2512.02206) (2025), DSWP audio [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). @egbred supplied the stereo manifest and lag method. Attachment bounds follow @yesetsissenov in T-1632. No raw inputs redistributed.
