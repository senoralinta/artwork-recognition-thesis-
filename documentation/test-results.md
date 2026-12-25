# Test results

## Recognition accuracy (artwork photos)

- Photos: 30
- Top-1 accuracy: 30/30 = 100.0%
- Top-3 accuracy: 30/30 = 100.0%
- Top-1 score when correct: min 0.775, mean 0.882, max 0.942

## Wrong top-1 predictions

None.

## Non-artwork photos

- Photos: 12; top-1 score: min 0.343, mean 0.481, max 0.624

## Unknown threshold

| Threshold | Artwork photos accepted | Accepted and correct | Non-artwork photos rejected | Other-artwork photos rejected |
|---|---|---|---|---|
| 0.60 | 30/30 | 30/30 | 11/12 | 1/25 |
| 0.65 | 30/30 | 30/30 | 12/12 | 2/25 |
| 0.70 | 30/30 | 30/30 | 12/12 | 6/25 |
| 0.75 | 30/30 | 30/30 | 12/12 | 14/25 |
| 0.80 | 27/30 | 27/30 | 12/12 | 21/25 |
| 0.85 | 24/30 | 24/30 | 12/12 | 24/25 |
| 0.90 | 15/30 | 15/30 | 12/12 | 25/25 |
| 0.95 | 0/30 | 0/30 | 12/12 | 25/25 |

Suggested threshold: 0.70 (overall correct decisions: 100.0% of all test photos).

## Famous artworks that are not in the reference set

- Images: 25; top-1 score: min 0.595, mean 0.739, max 0.891
- Correctly rejected at the deployed threshold 0.70: 6/25

| Image | Closest reference artwork | Score | Outcome |
|---|---|---|---|
| 1703534716-14fdab71c5763084a5ed.jpg | Mäda Primavesi (1903–2000) | 0.595 | rejected |
| 1703534910-5bd2a78f6e83815f1c01.jpg | Study of a Young Woman | 0.891 | wrongly accepted |
| 600x0 - Kopya.jpg | Portrait of a Woman with a Man at a Casement | 0.705 | wrongly accepted |
| American_Gothic.jpg | The Fortune-Teller | 0.676 | rejected |
| Birth_of_Venus.jpg | Venus and Cupid | 0.810 | wrongly accepted |
| CREATION-OF-ADAM - Kopya.jpg | Venus and Adonis | 0.708 | wrongly accepted |
| dunyanin-en-unlu-sanat-eserleri-hakkinda-bilinmeyenler-bellegin-azmi-eriyen-saatler.webp | Hagar in the Wilderness | 0.683 | rejected |
| dunyanin-en-unlu-sanat-eserleri-hakkinda-bilinmeyenler-opucuk.webp | Mäda Primavesi (1903–2000) | 0.786 | wrongly accepted |
| images (1).jpg | The Englishman (William Tom Warrener, 1861–1934) at the Moulin Rouge | 0.648 | rejected |
| images.jpg | Study of a Young Woman | 0.729 | wrongly accepted |
| Impression_Sunrise.jpg | Whalers | 0.763 | wrongly accepted |
| Las _Meninas.jpg | At the Procuress | 0.803 | wrongly accepted |
| Liberty_Leading_the_People.jpg | The Abduction of the Sabine Women | 0.690 | rejected |
| Nighthawks.jpg | Circus Sideshow (Parade de cirque) | 0.665 | rejected |
| Picasso_Guernica.jpg | Circus Sideshow (Parade de cirque) | 0.715 | wrongly accepted |
| Stańczyk_Jan_Matejko.jpg | Mezzetin | 0.767 | wrongly accepted |
| The_Arnolfini_portrait.jpg | Portrait of a Woman with a Man at a Casement | 0.796 | wrongly accepted |
| The_Garden_of_earthly_delights.jpg | The Harvesters | 0.749 | wrongly accepted |
| The_Last_Supper.jpg | The Adoration of the Shepherds | 0.797 | wrongly accepted |
| The_Night_Watch.jpg | Napoleon Commanding On Horseback | 0.807 | wrongly accepted |
| The_Raft_of_the_Medusa.jpg | The Baptism of Christ | 0.733 | wrongly accepted |
| Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg | View of Toledo | 0.717 | wrongly accepted |
| VASE-WITH-TWO-SUNFLOWERS-–-Vazoda-On-İki-Ayçiçeği.jpg | Still Life with Apples and a Pot of Primroses | 0.769 | wrongly accepted |
| Wanderer_above_the_Sea_of_Fog.jpg | Hagar in the Wilderness | 0.753 | wrongly accepted |
| Water_Lilies.jpg | Study for "A Sunday on La Grande Jatte" | 0.724 | wrongly accepted |

## Margin rule (top-1 score minus top-2 score)

- Artwork photos: min 0.011, mean 0.101, max 0.219
- Non-artwork photos: min 0.001, mean 0.013, max 0.035
- Other-artwork images: min 0.000, mean 0.022, max 0.098

Accept only if score >= 0.70 and margin >= the value below.

| Minimum margin | Artwork photos accepted and correct | Non-artwork photos rejected | Other-artwork images rejected |
|---|---|---|---|
| 0.00 | 30/30 | 12/12 | 6/25 |
| 0.01 | 30/30 | 12/12 | 12/25 |
| 0.02 | 28/30 | 12/12 | 16/25 |
| 0.03 | 27/30 | 12/12 | 18/25 |
| 0.04 | 27/30 | 12/12 | 23/25 |
| 0.05 | 27/30 | 12/12 | 24/25 |
| 0.06 | 26/30 | 12/12 | 24/25 |
| 0.07 | 24/30 | 12/12 | 24/25 |
| 0.08 | 20/30 | 12/12 | 24/25 |
| 0.09 | 15/30 | 12/12 | 24/25 |
| 0.10 | 15/30 | 12/12 | 25/25 |

| Other-artwork image | Score | Margin |
|---|---|---|
| 1703534716-14fdab71c5763084a5ed.jpg | 0.595 | 0.001 |
| 1703534910-5bd2a78f6e83815f1c01.jpg | 0.891 | 0.098 |
| 600x0 - Kopya.jpg | 0.705 | 0.010 |
| American_Gothic.jpg | 0.676 | 0.003 |
| Birth_of_Venus.jpg | 0.810 | 0.011 |
| CREATION-OF-ADAM - Kopya.jpg | 0.708 | 0.001 |
| dunyanin-en-unlu-sanat-eserleri-hakkinda-bilinmeyenler-bellegin-azmi-eriyen-saatler.webp | 0.683 | 0.005 |
| dunyanin-en-unlu-sanat-eserleri-hakkinda-bilinmeyenler-opucuk.webp | 0.786 | 0.036 |
| images (1).jpg | 0.648 | 0.014 |
| images.jpg | 0.729 | 0.049 |
| Impression_Sunrise.jpg | 0.763 | 0.014 |
| Las _Meninas.jpg | 0.803 | 0.018 |
| Liberty_Leading_the_People.jpg | 0.690 | 0.001 |
| Nighthawks.jpg | 0.665 | 0.065 |
| Picasso_Guernica.jpg | 0.715 | 0.034 |
| Stańczyk_Jan_Matejko.jpg | 0.767 | 0.016 |
| The_Arnolfini_portrait.jpg | 0.796 | 0.004 |
| The_Garden_of_earthly_delights.jpg | 0.749 | 0.023 |
| The_Last_Supper.jpg | 0.797 | 0.001 |
| The_Night_Watch.jpg | 0.807 | 0.005 |
| The_Raft_of_the_Medusa.jpg | 0.733 | 0.000 |
| Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg | 0.717 | 0.027 |
| VASE-WITH-TWO-SUNFLOWERS-–-Vazoda-On-İki-Ayçiçeği.jpg | 0.769 | 0.031 |
| Wanderer_above_the_Sea_of_Fog.jpg | 0.753 | 0.034 |
| Water_Lilies.jpg | 0.724 | 0.040 |
