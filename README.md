# Dreaming AI

An AI that lives through one week, sleeps seven nights and dreams. Then it takes an exam, to see if sleep made it smarter.

**This project is paused.** The code and its tests work, but no full run has been finished yet, so there are no results to show.

By day it hears what Zara says, an invented woman who is opening a cafe in Gilgit ([week.txt](week.txt)). At night:

1. **Replay.** It turns the lines of the day into short facts. A newer fact replaces an older one.
2. **Forget.** Lines that no night found important fade after two days.
3. **Dream.** Memories from different days meet. If something new follows from them, a second question checks the idea, and only a "yes" is kept.

After the week it takes the same 36 questions ([exam.json](exam.json)) in three ways: never slept, slept, and slept with dreams.
The exam was written before the first run, and the part that sleeps never sees it.

## Run it

It is free and needs no API key. Every AI service that is not on your own computer is refused.

1. Install [Ollama](https://ollama.com) and Python 3.10 or newer.
2. `ollama create local-ai -f Modelfile`
3. `python experiment.py` (on Windows, double-click `START-HERE.bat`)

If your computer is slow, fork this repository and run the `sleep` workflow under Actions.

Tests: `pip install pytest`, then `pytest`.
