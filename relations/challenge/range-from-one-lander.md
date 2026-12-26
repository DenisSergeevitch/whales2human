# Find range and bearing from one lander

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), [S3158N](../../SOURCES.md#s3158n-ships-near-the-recorders) |
| For | Teams that record underwater sound with fixed hydrophones. |
| They say | “quality, quantity, relevance, and readiness of data to be used” ([BioDCASE selection criteria](https://biodcase.github.io/challenge2027/call)). |
| You can now | You can now use recorded ship passes with AIS reference tracks to compare ways of estimating range and bearing from one lander. |
| Look here first | |
| Check it yourself | |
| One question | |
| Found by | [@lemonleks](https://github.com/lemonleks/whales2human/blob/788f900dd6/experiments/whale-distances/README.md#ships-does-the-sound-come-when-it-should) |
| Made by | |
| Way | Challenge: [BioDCASE task proposal](https://biodcase.github.io/challenge2027/call); Meeting: [DCLDE methods abstract](https://www.dclde.org/submit-abstracts). |
| Date | 2027-01-08: [BioDCASE proposal due](https://biodcase.github.io/challenge2027/call); 2027-01-20: notification; 2027-02-14: [DCLDE abstracts due](https://www.dclde.org/event-details); 2027-04-01: BioDCASE datasets and baseline published (tentative schedule). |
| Offered | |
| Came of it | |

## What has to be made

- [ ] 30 min: Draft the [two-page PDF](https://biodcase.github.io/documents/challenge2027/BioDCASE_Task_Proposal_Template.pdf). Keywords: marine acoustics, localization. Definition: Given four synchronized channels from one lander, return a ship’s horizontal range and bearing at each requested clip time. Can echoes recover range without a ship track? New task, not a repeat of [2026 alignment or whale detection](https://biodcase.github.io/challenge2026).
- [ ] 60 min: Group the [155 passes, 64 ships, nine deployments](https://github.com/lemonleks/whales2human/blob/788f900dd6/experiments/whale-distances/ships.json.gz) by vessel and recorder/site. Count development clips and hours; reserve fresh passes from unseen ships and sites for evaluation. Publish development labels and geometry; strip evaluation timestamps and identifiers, hold AIS labels back, forbid outside training data and AIS lookup. Estimate time to prepare and check labels.
- [ ] 45 min: Specify the scorer and baseline. Rank by mean horizontal error in metres, averaging within passes before averaging across passes; require every prediction. Estimate bearing from channel delays and range from echoes using [`ships_blind.py`](https://github.com/lemonleks/whales2human/blob/788f900dd6/experiments/whale-distances/ships_blind.py). Remove test-pass AIS clock fitting; score against independently aligned labels. [Earlier range test](https://github.com/lemonleks/whales2human/blob/788f900dd6/experiments/whale-distances/ships-blind.txt): only 10 of 36 found later passes had median range ratios within a factor of 1.2.
- [ ] 30 min: Write release terms. Credit [AEON](https://doi.org/10.25921/3xxc-dy12); clarify [CC0 versus “non-public” metadata](https://catalog.data.gov/dataset/acoustic-and-environmental-observation-network-in-the-northwest-atlantic-aeon-2021-2026) before redistributing. Cite [Marine Cadastre AIS](https://coast.noaa.gov/digitalcoast/data/vesseltraffic.html) (CC0). Propose open code and weights so AEON can reuse winning methods at no charge. Coordinator: name open; one volunteer must own the release and scoring.

## What is not sure

Unlikely to be accepted as-is. Ships are not whales; results won’t establish whale ranging. Testing on the same recorders can reward memorizing the site. The published AIS tracks cannot be a blind test.
