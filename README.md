# Wall of Observatories

[![Wall of Observatories: a world map of the observatories and research stations in the guide](assets/og.png)](https://servantsofknowledge.github.io/wall-of-observatories/)

**The world's observatories and research stations on one map and one wall: telescopes on mountaintops, radio dishes, neutrino labs, weather and magnetic observatories, field stations, and the bases of Antarctica and the Arctic.** Planetariums and public observatories are on the sister [Wall of Science Centres](https://servantsofknowledge.github.io/wall-of-science-centres/).

It is a sister of **[Wall of Museums](https://servantsofknowledge.github.io/wall-of-museums/)**, **[Wall of Archives](https://servantsofknowledge.github.io/wall-of-archives/)**, **[Wall of Galleries](https://servantsofknowledge.github.io/wall-of-galleries/)** and **[Wall of Libraries](https://servantsofknowledge.github.io/wall-of-libraries/)**, made by [Servants of Knowledge](https://servantsofknowledge.in/) and built the same way: one static site, no account, no ads, works offline after the first visit.

## Two layers

- **The world map** (`data/world-observatories.json`, built by `tools/world_observatories.py`): every item on Wikidata that is an astronomical, radio, solar, neutrino, geophysical, magnetic or weather observatory, an underground laboratory, or a research, field, biological or polar station (or a direct subclass of one; planetariums and public observatories left out) and has coordinates. Refreshed every Monday by `.github/workflows/world-observatories.yml`, which also adds states and cities (`tools/places.py`), photos and websites (`tools/photos.py`) and logos (`tools/logos.py`). It ships empty: the first push to `main` fills it.
- **The wall** (`data/observatories.json`, built by `tools/observatories.py`): a hand-picked list of 97 places in 40 countries, from Hanle, the GMRT and Kodaikanal to FAST, Super-Kamiokande, Paranal, Mauna Loa, Jodrell Bank and twenty-one places in Antarctica, including India’s Maitri and Bharati. Each has a short description, one treasure to look for where there is one, and how to visit or follow it.

All data work runs in GitHub Actions: the weekly world refresh, logos on wall changes, a weekly copy of wall photos (`photo-copies.yml`) and daily news (`news.yml`).

## Run it

Any static server: `python3 -m http.server` in this folder, then open http://localhost:8000.

## Add a place or an event

Add a row to `A` (or an event to `DAYS`) in `tools/observatories.py`, run `python3 tools/observatories.py`, and open a pull request. Places added on Wikidata reach the map at the next weekly refresh.

## Licence

Code: MIT. Data: see [LICENSE-DATA.md](LICENSE-DATA.md).
