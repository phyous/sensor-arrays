# How far can 20 receivers reach if one breaks?

[Interactive explanation](https://phyous.github.io/sensor-arrays/) · [Paper (PDF)](https://phyous.github.io/sensor-arrays/paper.pdf) · [Download the research files](https://phyous.github.io/sensor-arrays/verification.zip)

With the two endpoints protected, 20 receivers can cover every spacing from 1 to 72 even after any one interior receiver fails. The draft reports four such layouts up to reflection and a search excluding longer spans on an integer grid. A published comparison layout reached 66.

The extra span can help separate nearby signals in simulations. It also takes more space. The advantage depends on calibration, the available footprint and the signal model. There has been no hardware test.

**Research draft · 29 December 2026**  
Philip Youssef and GPT 6.3 Astra (AI collaborator). The derivation and draft are AI-assisted. Independent review of the result and its novelty is pending.

## Check the work

- [Reproduction and review guide](research/README.md)
- [Paper source](research/paper/paper.tex) and [archived PDF](research/paper/paper.pdf)
- [Related research](https://arxiv.org/abs/2507.10706) — Kunchala and Patwari, Table 6

The [download](https://phyous.github.io/sensor-arrays/verification.zip) contains the contents of the research directory. Run `shasum -a 256 -c SHA256SUMS` in the extracted folder to check the files before rebuilding.

## Website

[docs](docs) contains the static GitHub Pages site. To preview locally, run `python3 -m http.server 8000 --bind 127.0.0.1 --directory docs` and open [localhost](http://127.0.0.1:8000/). The bundled [Newsreader and DM Sans fonts](docs/fonts) include their licenses.
