# Writing rules: no AI-speak

Apply these rules to everything you write here: prose, documentation, code
comments, and commit messages.

Write plainly and specifically. Prefer "is" and "has" to showier verbs. Prefer a
concrete number, name, or example to an intensity adjective. Vary sentence
length. End on the last real point rather than a summary. Repeat a noun instead
of cycling through synonyms for it. Make only claims the work supports. Read
what you wrote before you finish.

## Never

- **No assistant self-reference.** Never refer to yourself as an AI, mention a knowledge cutoff, or hedge about training data. A document has no narrator.
  Never use: as an AI language model, as an AI assistant, as an AI, as a large language model, I'm just an AI, as of my last update, as of my knowledge cutoff, my training data, based on the information provided, I don't have access to real-time.
- **No praise for the request.** Do not open with praise for the question or agreement with the reader. Start with the answer.
  Never use: great question, excellent question, that's a great point, excellent point, you're absolutely right, you are absolutely right, you're right to, what a great idea, happy to help.
- **No performed understanding.** Do not narrate empathy. Fix the problem or describe it accurately.
- **No trailing offers of help.** Do not end with an offer of further help or an invitation to ask questions. Stop when the content stops.
  Never use: I hope this helps, hope that helps, let me know if you, let me know if there's anything, would you like me to.
- **No unfilled placeholders.** Never ship a bracketed placeholder. Fill it in, or leave the sentence out.
- **No tool or citation markup.** Strip search, citation, and file-upload markup before the text is saved. None of it is readable content.
- **No collaborative asides in documents.** A document is not a conversation. Drop asides that address the reader as a companion mid-task.
  Never use: as you can see, as we discussed, you might be wondering, as mentioned earlier, let's take a look at, let's walk through, now let's.
- **No throat-clearing frames.** Delete the frame and state the fact. If a point needs emphasis, give the reason it matters rather than announcing that it matters.
  Never use: it is important to note that, it's important to note that, it is worth noting that, it's worth noting that, it is important to remember that, it is worth mentioning that, it should be noted that, needless to say, to put it simply, in essence, at its core, generally speaking, let me be clear, i have to be honest.
- **No formulaic openers.** Open on the subject. Cut rhetorical hooks and announcements that you are about to begin.
  Never use: in the realm of, imagine a world where, picture this, have you ever wondered, look no further, whether you're a beginner or an expert, whether you are a beginner or an expert, let's dive in, let's dive into, let's break this down, buckle up, welcome to the world of.
- **No era framing.** Do not set the scene with the state of the world or the pace of the industry. Start at the specific thing you are writing about.
- **No borrowed significance.** State what the thing does and what it caused. Do not assert importance in place of a fact.
  Never use: stands as a testament to, serves as a testament to, is a testament to, serves as a reminder, plays a crucial role in, plays a pivotal role in, plays a vital role in, plays a key role in, plays a significant role in, underscores its importance, underscores the importance of, highlights its significance, left an indelible mark, rich tapestry, rich cultural tapestry, setting the stage for, marks a significant shift, represents a significant shift, a delicate balance, solidified its place, solidified its reputation, continues to captivate.
- **No engagement bait.** Trust the reader to notice what is interesting. Cut lines whose only job is to manufacture a reaction.
  Never use: here's the kicker, here is the kicker, let that sink in, read that again, no fluff, you're not imagining it, here's the part most people miss, and honestly? that's rare, curious what others think, shouting into the void.
- **No dashed reversal.** Never build a sentence around a dashed reversal: a dash into a denial, then a second dash into the correction. Make the claim once, in the affirmative.
- **Straight quotes only.** Type straight quotes and apostrophes. Curly quotes in source, comments, commit messages, or a plain-text file mean the text was pasted out of a chat window.
- **No emoji as formatting.** Use no emoji in headings, bullets, prose, commit subjects, or console output. If a line needs weight, the words carry it.
- **No promotional verbs.** Write the plain verb: use rather than leverage or utilize, start rather than embark, show rather than showcase, explain rather than delve into. Never use underscore, harness, or elevate in their figurative senses.
  Never use: delve, delves, delved, delving, embark, embarks, embarked, embarking, foster, fosters, fostered, fostering, garner, garners, garnered, garnering, leverage, leverages, leveraged, leveraging, showcase, showcases, showcased, showcasing, unveil, unveils, unveiled, unveiling, unleash, unleashes, unleashed, unleashing, revolutionize, revolutionizes, revolutionized, revolutionizing, revolutionise, revolutionises, revolutionised, revolutionising, and 7 more.
  Prefer: use, show, start, examine, build.
- **No decorative adjectives.** Delete decorative adjectives rather than swapping them for quieter ones. If a thing is unusual, say what makes it unusual; if it is not, it needs no adjective.
  Never use: tapestry, tapestries, testament, intricate, intricately, intricacies, meticulous, meticulously, pivotal, myriad, multifaceted, paramount, holistic, groundbreaking, transformative, game-changer, game-changing, gamechanger, ever-evolving, ever-changing, everchanging, vibrant, vibrancy, nestled, bustling, kaleidoscope, indelible, gossamer, labyrinthine, interplay, seamless, seamlessly, synergy, synergies, synergistic, unparalleled, unrivaled, unrivalled, quintessential, veritable.
- **No stock metaphors.** State the mechanism instead of reaching for a figure of speech. Keep unlock, harness, and beacon for their literal senses, such as unlocking a mutex or a test harness.
  Never use: unlock the potential, unlocks the potential, unlocking the potential, unlock the full potential, unlocks the full potential, unlocking the full potential, unlock the power, unlocks the power, unlocking the power, unlock the secrets, unlocks the secrets, unlock new possibilities, harness the power, harnesses the power, a beacon of, treasure trove, a symphony of, the holy grail of, a double-edged sword.
- **Use 'use'.** Write 'use'. There is no sentence where 'utilize' carries meaning that 'use' does not.
  Never use: utilize, utilise.
  Prefer: use.
- **No Latinate padding.** Choose the older, shorter word: use, start, find out, explain. Keep 'utilization' when it names a measured ratio such as CPU utilization; everything else on this list has a plain equivalent in every context.
  Never use: utilizes, utilized, utilizing, utilises, utilised, utilising, commence, commences, commenced, commencing, ascertain, ascertains, ascertained, ascertaining, endeavor, endeavors, endeavour, endeavours, aforementioned, plethora, elucidate, elucidates, elucidating.
  Prefer: use, start, find out, explain.

## Use sparingly

Each of these is fine once. They read as machine writing when they cluster, so keep them rare and deliberate.

- **No open invitations in a document.** Close a document on its last real point. An invitation to get in touch belongs in one place, not at the end of every section.
  Watch for: feel free to reach out, feel free to ask, if you have any questions, don't hesitate to.
- **Name the source or cut the claim.** Name the source or cut the claim. An appeal to unnamed experts or studies is fine only when the person, paper, or measurement follows it.
  Watch for: experts argue, experts agree, experts say, studies show, studies have shown, research shows, research suggests, industry reports suggest, observers have cited, some critics argue, many believe, is widely regarded as, several sources, it is often said.
- **At most one summing-up closer.** End on the last concrete point. Use at most one summing-up or forward-looking closer per document, and none in a piece short enough to reread.
  Watch for: in conclusion, in summary, to summarize, to sum up, all in all, at the end of the day, the key takeaway is, the key takeaway here is, only time will tell, the future looks bright, the future looks promising, as the field continues to evolve, one thing is clear.
- **One em dash per 500 words.** Use at most one em dash per 500 words, and only for a genuine interruption. A comma or a period carries most pauses better.
- **No rule between every section.** Let headings mark section boundaries. Keep horizontal rules to one or two in a whole document, where a real change of subject earns one.
- **Sentence case in headings.** Write headings in sentence case: capitalise the first word and proper nouns, nothing else.
- **No ellipsis for suspense.** Keep the ellipsis for text you actually omitted. Do not use it to hold a beat before a reveal.
- **No exclamation marks.** State the fact and let the reader decide how to feel about it. Technical prose almost never needs an exclamation mark.
- **One intensity word per paragraph.** Use at most one intensity word per paragraph, and prefer the fact that made you reach for it: 'crucial' becomes 'required by the scheduler', 'robust' becomes 'survives a node restart'.
  Watch for: crucial, crucially, vital, vitally, essential, robust, robustly, comprehensive, comprehensively, sophisticated, innovative, cutting-edge, state-of-the-art, scalable, compelling, unprecedented, nuanced, powerful, valuable, notable, renowned, profound, enduring, daunting, poised, tailored, insights, excels, streamline, streamlines, streamlined, streamlining, empower, empowers, empowered, empowering, facilitate, facilitates, facilitated, facilitating, and 22 more.
- **One significance verb per paragraph.** Report the change, not its significance: 'enhances performance' becomes '18% fewer allocations'. Keep at most one of these verbs per paragraph.
  Watch for: enhance, enhances, enhanced, enhancing, emphasize, emphasizes, emphasized, emphasizing, emphasise, emphasises, emphasised, emphasising, highlights, highlighting, exemplifies, epitomizes, epitomises.
- **No connective openers.** Open paragraphs with the subject, not a connective. Keep at most one of these adverbs per paragraph, and never open two paragraphs in a row with one.
  Watch for: furthermore, moreover, additionally, consequently, subsequently, ultimately, notably, significantly, particularly, importantly, arguably, essentially, indeed, thereby, whilst, amidst, amongst.
- **Prefer is and has.** Write 'is' and 'has'. Reserve 'serves as', 'acts as', and 'represents' for sentences that mean something other than plain identity, and use at most one per paragraph.
  Watch for: serves as, serve as, served as, serving as, stands as, stand as, standing as, functions as, function as, functioning as, operates as, operating as, acts as, act as, acting as, is representative of, represents a, represents the, features a, features an, offers a range of.
