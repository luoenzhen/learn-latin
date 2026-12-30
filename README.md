# Latin from zero

A Latin course in English for complete beginners. It ends in reading the Vulgate and Dante's Latin works.

Live at https://luoenzhen.github.io/learn-latin/

- 2,118 words in five stages, chosen by how often they appear in the Vulgate and in Dante
- 61 grammar lessons with recorded examples and questions
- 50 passages with recordings and translations
- the whole Clementine Vulgate with the Douay-Rheims translation, and all of Dante's Latin works, with a note behind every word
- spaced reviews, placement and stage tests, progress and backup

## Run it

It is plain HTML, CSS and JavaScript with no build step:

    python3 -m http.server 8000

Then open http://localhost:8000. As a plain website, progress is kept in the browser. As a Claude artifact it also syncs to the reader's account.

## Layout

| Path | What it holds |
| --- | --- |
| `index.html`, `css/`, `js/` | the page |
| `data/` | words, lessons, passages, and one file per book in `data/b/` |
| `audio/` | recordings, many clips to a file; `data/audio.json` has their byte lengths |
| `manifest.json`, `sw.js`, `icons/` | what makes the site installable and lets it work offline |
| `build/` | the scripts and hand-written content that made `data/` and `audio/` |

The scripts ran in the order `s1.py` to `s9.py`, then `tts.py` for the voice, then `s9.py` again to pack the audio. They read downloaded sources from `/tmp/src` and the voice from `/tmp/voice`, and work in `/tmp/b` with the lessons and passages (`build/content/`) as `/tmp/b/c`. Afterwards the files in `data/t/` were merged into `data/passages.json`.

Since then the files in `data/` are corrected in place, so `s1.py` to `s9.py` must not be run over them again. These scripts do it, and running one twice is harmless:

- `build/fix.py`: headwords, word tables, meanings, notes on spelling and look-alikes. New corrections go here.
- `build/unknown.py`: meanings for Bible words outside the course, from Whitaker's Words, the course's own headwords and `build/extra.txt`.
- The word notes of the library, in this order (all but the last print what they changed with `-n` and change nothing):
  1. `build/rare.py`: meanings for rare Bible and Dante words (`extra.txt`, `dante.txt`, `forms.txt`) and which words are names (`names.txt`, `notnames.txt`).
  2. `build/heads.py`: joins words listed twice, puts right the meanings that do not fit the Vulgate (`glosses.txt`), names taken for words (`names2.txt`) and headings of names (`nameheads.txt`).
  3. `build/tags.py`: notes that chose the wrong word (`homographs.txt`, `samehead.txt`) or a form the word cannot have.
  4. `build/passages.py`: copies those notes to the course passages.
  5. `build/count.py`: how often each course word occurs, and the percentages shown.
- `build/tidy.py`: removes printing slips from the English Bible.
- `build/examples.py`: the example sentence of every course word (`examples.txt`), each one read against the word's meaning, with the word marked in the Latin and in the English.
- `build/english.py`: the English Bible.
- `build/clips.py`: finds the recordings that a corrected headword needs made again, and packs them.

## Publish a change

GitHub Pages serves `main`. Before a push that changes the site, run

    python3 build/sw.py

It writes the list of files and their hashes into `sw.js`. Installed copies only notice a new version when that list has changed.

## Sources and licences

| Part | Source | Terms |
| --- | --- | --- |
| Latin Bible | Clementine Text Project | public domain |
| English Bible | Douay-Rheims, Challoner revision, from [Project Gutenberg](https://www.gutenberg.org/ebooks/8300) by way of [douay-rheims-json](https://github.com/isaacronan/douay-rheims-json) (MIT) | public domain |
| Dante's Latin works, analysed | [UD Latin UDante](https://github.com/UniversalDependencies/UD_Latin-UDante) | CC BY-NC-SA 3.0 |
| New Testament analysis | [UD Latin PROIEL](https://github.com/UniversalDependencies/UD_Latin-PROIEL) | CC BY-NC-SA 3.0 |
| Vowel lengths | [latin-macronizer](https://github.com/Alatius/latin-macronizer) | GPL 3 |
| Rarer meanings | Whitaker's Words, with about 3,500 written or corrected for this course | free for any use |
| Voice | [Piper](https://github.com/rhasspy/piper), Italian voice Paola | see the voice's model card |

Because of the treebanks, the data here is for non-commercial use, with credit, under the same terms. The lessons, easy readings, course glosses and translations of Dante were written by Claude and have not been checked by a Latin teacher. Word analyses outside the treebanks were made by a program and can be wrong.
