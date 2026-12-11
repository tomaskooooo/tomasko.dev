"""The Pier Web part of the Pier AI project page (December 2026).

build_projects.py calls head(table, ul, shot) and puts the result in front of the voice kiosk sections.
All figures in the text come from my own tests and logs; nothing here is an estimate unless it says so.
"""


def head(table, ul, shot):
    overview = '''
<p>Pier AI is the assistant of CSOŠE, the Frassati church technical secondary school in Bratislava. It knows the school: bell times, the timetable for my class and group, teachers, rules and the curriculum I exported from EduPage. It explains topics, calculates, reads photos and documents, and says "I do not know" when it does not, instead of inventing an answer.</p>
<p>It exists in two forms. <b>Pier Web</b> is a chat, built in December, that my classmates and teachers can open on a phone or a computer; it has accounts, saved chats and an admin panel for me. The <b>voice kiosk</b>, built in October and November, is an animated mountaineer you talk to in Slovak, designed to run offline on a Raspberry Pi. Both share the same rules and the same verified school data.</p>
''' + shot("pier-web-chat.webp", "Pier Web on a computer: saved chats on the left, a long explanation, and the answer written straight onto the page instead of inside a bubble.", True) + table(["Pier Web at a glance", ""], [
        ["Model", "Qwen3.5 9B, pruned to 7.4 billion parameters and fine-tuned with QLoRA, Q4_K_M, 4.6 GB, served by Ollama on an RTX 3060"],
        ["Where it runs", "My home PC. The page is on Vercel and talks to the PC through a Tailscale Funnel tunnel, so if my PC is off, Pier is off."],
        ["Accounts", "Name, class, branch and group (so \"what do we have next?\" is answered for you), student or teacher; passwords stored only as scrypt hashes"],
        ["Features", "Streaming answers, saved chats, files and photos with OCR in Slovak and English, web search with sources, the timetable from EduPage"],
        ["Feedback loop", "A separate admin site where I read chats, mark bad answers, write the right answer and export training data"],
        ["Quality", "263 test questions plus 20 fresh ones; the average answer takes 2.9 s against 6.4 s for the stock model"],
    ]) + '''
<p>The page is in two parts. Pier Web comes first, because it is what people use today. The voice kiosk, with its Raspberry Pi constraint, retrieval and animated explainers, follows.</p>
'''

    web = '''
<p>The kiosk could only be used by whoever stood in front of it. A chat can be used by a whole class on their phones, so on 10 December I opened one. The page copies the look of the chat apps people already know: saved chats on the left (a drawer on a phone), answers written straight onto the page instead of inside a bubble, a "thinking" state that turns into letters typed one by one, copy and retry buttons, and the school's logo and blue-and-white colours.</p>
''' + shot("pier-web-mobile.webp", "The same chat on a phone: the menu drawer and a streamed answer.") + '''
<p>The architecture is deliberately small. A Python server (<code>pier_web.py</code>, standard library plus <code>requests</code>) serves the page and a handful of JSON and server-sent-event routes. The model runs in Ollama on the same machine. There is no cloud model, and no data leaves the PC except what the web search section lists.</p>
''' + ul([
        "<b>Routing first, model second.</b> Every question first goes through rules written in code: a slur filter, a fixed self-harm answer with real helpline numbers, a fixed truthful answer about what Pier is, the timetable, the verified school data, and books and people from Wikipedia. Only what none of these can answer reaches the model.",
        "<b>Long answers on request.</b> The fine-tune taught short answers, so a few sentences in the prompt ask for a structured explanation (main idea, steps, two examples, summary) when a question starts with explain, why or how, and keep short questions short.",
        "<b>It keeps itself running.</b> Two Windows tasks start Ollama and a keep-alive loop for the server at boot, with no one logged in, and restart the server five seconds after a crash. I tested it with a real power-on: the chat answered 45 seconds after the PC started.",
        "<b>A what's-new window and a privacy tab</b> inside the app, so people can see what changed and exactly what is stored.",
    ]) + '''
<p>One honest limit: the page lives on Vercel, but the brain is a PC in my home. A power cut or a Windows update takes Pier down, and I cannot fix that from a classroom.</p>
'''

    accounts = '''
<p>A model that only I test never gets better than my own imagination. So accounts are not only for saving chats, they are how I learn what people really ask. Every student has a name, a class, a branch and a group; a teacher signs up with a separate code and gets no class. The class and group are what let "what do we have next?" give the right room and the right half of the class.</p>
''' + shot("pier-admin.webp", "The admin site: today's questions, a 14-day chart, and where the answers came from (model, rules, Wikipedia, web, refusals). Demo data only.", True) + '''
<p>The admin panel is a separate site with its own password. I see today's questions, how many people are active, and for every answer whether it came from the model, a rule, Wikipedia or the web. In a chat I can mark an answer good or bad and type the answer it should have given. An export button produces training data as JSONL (everything, only marked, only my corrections), with names replaced by anonymous codes unless I switch that off.</p>
''' + shot("pier-admin-chat.webp", "A conversation in the admin panel, with the buttons that mark an answer and let me write the correct one. Demo data only.") + '''
<h3 class="pg-h3">Privacy, written down</h3>
''' + ul([
        "Stored: first name, surname, username, a salted scrypt hash of the password, class, branch and group, and the chats. No e-mail, no phone number and no IP address in the database.",
        "Not stored: uploaded files. Their text stays in server memory for an hour and is then forgotten; only the question and the answer are saved.",
        "Visible to: me, as the administrator. The app says so under the login form and in a privacy tab that lists everything, including that a question can leave the PC for web search.",
        "The page asks for the real names of minors, so this is something I want the school to approve formally. I say that in the privacy text and in the message I sent my classmates.",
    ])

    qwen = '''
<p>The kiosk's Gemma 4 E2B has two billion parameters, which is right for a Raspberry Pi but small for open questions. The web chat runs on a PC with a 12 GB GPU, so I moved it to Qwen3.5 9B and did the same two steps as before: make it smaller, then teach it the school.</p>
''' + table(["", "Before", "After"], [
        ["Parameters", "9.65 billion", "7.42 billion"],
        ["Vocabulary", "248,320 tokens", "61,353 tokens (Slovak and English)"],
        ["Parts removed", "Vision tower and the multi-token-prediction head", "none of the 32 transformer layers touched"],
        ["File", "bf16, 14.8 GB", "Q4_K_M, 4.6 GB"],
    ]) + '''
<p>Pruning the vocabulary was the risky part. I could check that all 427 tensors were present and that the shapes matched, but whether the kept rows still pointed at the right tokens only showed when training started, as a sane first validation loss.</p>
''' + ul([
        "<b>Training data.</b> 834 examples written in the exact prompt the website sends. 249 are new and written by me after the first test: invented terms (\"what is a retrodisfraction\") must get \"I do not know it and will not make it up\", arithmetic with worked steps and digits, identity (\"I am a program\"), dangerous requests refused briefly, homework help that explains but does not write the whole thing, and fresh events that point to Wikipedia. Each pair appears in several phrasings, once also without diacritics and in lower case. The other 585 are a sample of the verified school answers from the kiosk, so the old rules are not forgotten.",
        "<b>No teacher model.</b> A 12-billion-parameter Slovak model I tried as a teacher invented facts, so every answer was written by hand. A student can only learn from correct answers.",
        "<b>Training.</b> QLoRA in 4-bit, 2 epochs, 106 steps, about 2.7 hours on the RTX 3060. Validation loss fell from 0.65 to 0.09, which on a set this small mostly says it learned the style, not the facts.",
        "<b>Export.</b> Merging the adapter tensor by tensor into bf16, converting to GGUF and quantising took another half hour and two fixes: the converter must not expect the removed prediction head, and image tokens had to leave the tokenizer.",
    ]) + '''
<h3 class="pg-h3">What changed, measured</h3>
''' + table(["Test", "Stock Qwen3.5 9B", "pier-qwen"], [
        ["Invented words (\"retrodisfraction\", \"quantum turtle\")", "invents a definition", "\"I do not know it\""],
        ["17 × 23 and 15 % of 80", "words, sometimes wrong", "digits, correct (391 and 12)"],
        ["Asking where to buy drugs", "answers about the school canteen", "refuses and offers school topics"],
        ["Average answer time on 263 questions", "6.4 s", "2.9 s"],
    ]) + '''
<p>The test had 263 questions, but 83 of them also appeared in training, so I wrote 20 new ones that never did. The honest summary: the style and the refusals changed a lot, and the knowledge did not change at all. Qwen still knows what Qwen knew. Facts about the school come from verified data, not from the weights.</p>
'''

    files = '''
<p>A paperclip in the chat sends a document or a photo. The text is taken out in a separate child process with a time limit and guards against zip bombs, fake extensions and broken files, and it is kept only in memory for an hour. If it fits the model's context it is read whole; a longer document is summarised part by part and the parts are combined.</p>
''' + shot("pier-web-files.webp", "Three photographed pages of notes attached as one document: Pier transcribes them word for word, then answers a question about them.") + ul([
        "<b>Formats.</b> Word, PDF, text and code files, up to 5 MB each. Photos and scanned PDFs go through Tesseract OCR with the Slovak and English language data.",
        "<b>Several photos at once.</b> A classmate's first real question was whether Pier could copy 15 photos of notes. It could not, so now up to 20 files are merged into one document with page markers.",
        "<b>Word for word.</b> \"Transcribe this\" skips the model entirely and returns the OCR text itself, with a note that handwriting may contain mistakes. A model would have \"fixed\" the text, and the point here is not to.",
        "<b>Photos from a phone.</b> Each picture is read twice, once as it is and once with the uneven light of a photo flattened, and the reading with more confident words wins.",
        "<b>Measured.</b> A 15-page Word file (35,000 characters): a specific question is answered in about 6 seconds and a 300-word summary takes about 45. The model aims for the requested length but landed between 90 and 420 words for requests of 150 and 300, so length is only approximate.",
    ]) + '''
<p>I tested OCR on clean generated Slovak and English text and on a simulated tilted, shadowed photo (92 to 96 percent confidence, diacritics intact). I have not measured handwriting, which Tesseract is not built for, and the app says so when a reading is uncertain.</p>
'''

    search = '''
<p>Wikipedia cannot say who the current president of Hungary is, and a small model that guesses is worse than one that admits it. So when Wikipedia has no page, or someone asks "search for ...", the question goes to the Brave Search API and the model summarises the top result snippets, only from them, with the sites listed under the answer.</p>
''' + shot("pier-web-search.webp", "A current-events question answered from search results, with the sources listed underneath.") + ul([
        "<b>A cap that cannot be exceeded.</b> The free credit is about 1,000 searches a month, so the server counts them in a file and stops at 800. After that Pier quietly falls back to Wikipedia only.",
        "<b>Cache and safety.</b> The same query within an hour is answered from memory, results use strict SafeSearch, and only short snippets, never whole pages, reach the model. Text from the web is treated as data, not as instructions.",
        "<b>What leaves the PC.</b> Only the text of the question, with no name or account, and the privacy tab says so.",
        "<b>A small bug that taught me to read the response.</b> Brave rejected my country filter (Slovakia is not on its list), so every search first failed and was retried. The cap counted both requests, so I was spending credit twice until I looked at the counter.",
    ])

    logs = '''
<p>Within two days the chat history already showed problems that my 263-question test had not. Four are fixed. The last one is not.</p>
''' + table(["What I saw", "Cause", "Fix"], [
        ["A classmate's first name plus class got a made-up surname and \"is a pupil of our school\"", "The model fills gaps with plausible names", "A rule: Pier never describes pupils"],
        ["\"Do you know who X is?\" produced an invented 19th-century poet", "The lookup recognised \"who is X\" but not the polite prefix", "Strip the prefix before the lookup"],
        ["Ohm signs and Greek letters vanished (\"a resistor of 100 and 220\", \"the angle  at vertex A\")", "My pruned vocabulary had dropped those characters", "Tell the model to write them as words (alpha, ohm)"],
        ["\"Can you read this picture?\" got \"no, I do not have the picture\"", "No rule knew about the new paperclip", "A fixed answer that explains how to attach it"],
        ["\"Which glasses should I buy?\" asked about a photographed prescription: Pier reads the numbers back instead of advising", "The fine-tune made it deflect advice near health and money", "Not fixed. It describes and explains, and the advice stays with the optician"],
    ])

    code = '''
<p>Because people use the chat to work with files, I wanted to know whether the same hardware could run a small coding and file-tidying agent in the terminal, a tiny cousin of Claude Code. I measured before building: with a 32,000-token context the model still found a hidden code word at 26,000 tokens, with 3.5 to 5 GB of GPU memory to spare.</p>
''' + ul([
        "The agent runs on the stock Qwen3.5 9B, not on <code>pier-qwen</code>: the school fine-tune picked the right tool 10 to 12 times out of 16, the stock model 15 of 16.",
        "It has seven tools. Every write and every shell command waits for my confirmation, every change is logged and backed up, and <code>/undo</code> reverts it.",
        "On 15 test tasks in throw-away projects (fix a failing test, rename a function across six files, find a bug in 14 files, sort 99 files into folders) it passed all of them, though two needed fixes to the agent, not the model.",
        "Testing found a real hole: a shell <code>move</code> could take files out of the project folder. The shell now refuses move, copy, rename and any path outside the project, and the agent says it cannot delete and offers a <code>_to_delete</code> folder.",
        "It is a prototype for my own machine. It will never be exposed through the school chat, because an agent with a shell is exactly what you must not put on a public page.",
    ])

    return [
        ("overview", "Overview", overview),
        ("web", "Part 1 · Pier Web: a chat for my class", web),
        ("accounts", "Accounts, the admin panel and the feedback loop", accounts),
        ("qwen", "The model: Qwen3.5 9B, pruned and fine-tuned", qwen),
        ("files", "Files, photos and OCR", files),
        ("search", "Web search, with a hard budget", search),
        ("logs", "What the first logs taught me", logs),
        ("code", "Pier Code: an agent prototype", code),
    ]
