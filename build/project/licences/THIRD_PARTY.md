# Third-party software, voices and fonts

Python packages keep their own licence files inside `runtime/Lib/site-packages/*.dist-info`.
The window program (Flutter and its plug-ins) keeps its notices in `app/view/data/flutter_assets/NOTICES.Z`.

| Part | Version | Licence | Used for |
|---|---|---|---|
| Python | 3.12 | PSF | runtime |
| Flet, flet-web, flet-desktop, flet-audio, flet-audio-recorder | 1.2.0 | Apache-2.0 | interface, sound, microphone |
| Flutter and plug-ins, inside the Flet window program | with Flet 1.2.0 | BSD-3-Clause and others | window |
| libmpv, inside the Flet window program | with Flet 1.2.0 | LGPL-2.1-or-later or GPL, depending on how it was built | not used by this app; it ships with Flet's prebuilt window |
| FastAPI, Starlette, Uvicorn | see requirements-server.txt | MIT, BSD | website |
| SQLAlchemy | 2.1.10 | MIT | database |
| httpx | 0.29.0 | BSD | secure requests |
| Pydantic | 2.14.4 | MIT | checking data |
| pypdf | 7.4.2 | BSD | reading a CV |
| NumPy | 2.5.5 | BSD | sound data |
| sherpa-onnx | 2.0.4 | Apache-2.0 | running the speech models |
| ONNX Runtime | 1.32.0 on the website; inside sherpa-onnx on Windows | MIT | running the speech models |
| kaldi-native-fbank | 1.24.0, website only | Apache-2.0 | preparing sound for the speech models |
| Supertonic 3 speech model (Supertone Inc.) | 2026-05-11, int8 | model: OpenRAIL-M; code: MIT | the voices of Lily and Sam, recorded and live |
| Parakeet TDT-CTC 110M, English (NVIDIA) | int8 export by the sherpa-onnx project | CC BY 4.0 | understanding spoken English |
| Silero VAD (Silero Team) | int8 export by the sherpa-onnx project | MIT, see `Silero-VAD-MIT.txt` | noticing that the learner has finished speaking |
| Whisper base (OpenAI) | int8 export | MIT | optional: understanding spoken Arabic |
| Gemma 4 26B (Google), run by Cloudflare Workers AI | not part of this package | Apache-2.0; Cloudflare's own terms for the service | the conversation, when the operator has connected it; the first page says what is sent, and every learner can switch it off |
| sounddevice, with PortAudio | 0.5.6 | MIT | sound and microphone on Windows |
| soundfile, with libsndfile | 0.14.0 | BSD; libsndfile: LGPL-2.1-or-later | decoding the recorded lines on Windows |
| Fluent Emoji 3D (Microsoft), from the npm package `@lobehub/fluent-emoji-3d` | 1.1.0 | MIT, see `Fluent-Emoji-MIT.txt` | the pictures of menus, stories, idioms and games in `ui/assets/emoji` |
| IBM Plex Sans Arabic | | SIL OFL 1.1 | font |
| psycopg | 3.3.11 | LGPL-3.0 | only when the website uses PostgreSQL |
| Brotli | 1.2.1 | MIT | smaller downloads, website only |

**The word lists.** Which words belong to levels A1 to B2 follows four PDF files that the owner supplied: word lists by the channel EnglishPT, after the Oxford
lists by level. The meanings, the sentences and their translations in this product were written for it; the sentences of those files were not taken.

**The idioms.** A hundred of the 180 idioms follow a list that the owner supplied. The word-by-word readings, meanings, conversations and sentences were written for this product.

**The stories.** The fables of Aesop, the tales of Juha, "Stone Soup", "The Three Bears", "The Little Hen", "The Giant Carrot", "The Cracked Pot", "The Ugly Duckling" and "The Emperor's New Clothes" (H. C. Andersen),
"The Jar of Olives" and "The Fisherwoman and the Genie" (after the Thousand and One Nights), King Midas, "The Two Gifts" (after O. Henry, 1905) and "The Three Questions" (after Leo Tolstoy) are old works
in the public domain, told here in new words. The other stories were written for this product.

**Which wrong answers are too close to the right one** was worked out once with WordNet 3.1 and the word vectors `wink-embeddings-sg-100d` (MIT, GRAYPE Systems).
Neither is part of this package; the result is the list of word pairs in `content_src/words/near.txt`. WordNet 3.1 Copyright 2011 by Princeton University. All rights reserved.
THIS SOFTWARE AND DATABASE IS PROVIDED "AS IS" AND PRINCETON UNIVERSITY MAKES NO REPRESENTATIONS OR WARRANTIES, EXPRESS OR IMPLIED. BY WAY OF EXAMPLE, BUT NOT LIMITATION,
PRINCETON UNIVERSITY MAKES NO REPRESENTATIONS OR WARRANTIES OF MERCHANTABILITY OR FITNESS FOR ANY PARTICULAR PURPOSE OR THAT THE USE OF THE LICENSED SOFTWARE, DATABASE OR
DOCUMENTATION WILL NOT INFRINGE ANY THIRD PARTY PATENTS, COPYRIGHTS, TRADEMARKS OR OTHER RIGHTS.

**Attribution that CC BY 4.0 asks for:** this product contains the speech recognition model "Parakeet TDT-CTC 110M" by NVIDIA, licensed under
Creative Commons Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/). The sherpa-onnx project converted it to ONNX and to 8 bits.
The app shows this line under Settings, More options. Keep it there.

**Before you sell or publish the product**, ask someone who can judge licences to read three items:
the use restrictions of OpenRAIL-M, which apply to the voice model; libmpv inside Flet's prebuilt window; and the choice of words by level that comes from the four supplied files.

The characters Lily and Sam, the drawn scenes, the app icon, the sounds of the games, lessons, sentences and dialogues were made for this product. No celebrity or real person's voice or face is used or imitated.
`Marks.ttf` is a tiny font of our own with empty glyphs; the IBM Plex files are unchanged, apart from being packed as WOFF2 for the website.
