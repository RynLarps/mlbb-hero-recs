# mlbb hero recs

pick 3 heroes you like, it tells you what else to try. built off real pro picks, not vibes.

**try it:** https://rynlarps.github.io/mlbb-hero-recs/

## how it works

liquipedia lists every team's picks in role order (exp, jungle, mid, gold, roam). so "team X, season 17, slot 2" is basically one jungler. that gives me a hero pool for every pro player across MPL PH, ID and MY seasons 16 to 18 (1,620 games).

two heroes count as "similar" if the same players keep picking both. like if a lot of junglers who play ling also play fanny, those two are close. you pick heroes, it adds up how close every other hero is to them and shows the top 6, plus which of your heroes it's closest to.

you can also filter by role, like "i main jungle but i want a gold laner that fits how i play".

heroes with less than 10 pro picks don't get recommended (too little data to trust). heroes with no pro games at all are faded out.

## does it actually work

tested it like this: learn from seasons 16 and 17, then for season 18 players, show it 3 heroes they played, hide a 4th, and see if the hidden one shows up in the top 5. 3,560 tries.

| method | hidden hero in top 5 |
|---|---|
| this | **29.2%** |
| most-picked heroes in the same role | 25.6% |
| most-picked heroes overall | 4.7% |
| random | 4.8% |

so it beats random by a lot, but it's only a bit better than "just suggest the popular heroes for that role". most of what it learns is role. honest result. it also only knows the late-2026 pro meta, and pros don't pick like ranked players do.

## run it

```
python3 build.py data/drafts.csv path/to/model.js
```

prints the test above and writes `web/recs.js`. `model.js` comes from my [mlbb draft predictor](https://github.com/RynLarps/mlbb-draft-predictor) (for the hero list and roles), same goes for `data/drafts.csv` and the icons. then just open `web/index.html`, no server needed.

## credits

match data from [Liquipedia](https://liquipedia.net/mobilelegends), licensed CC BY-SA 3.0. hero art © moonton, used for a non-commercial fan tool.
