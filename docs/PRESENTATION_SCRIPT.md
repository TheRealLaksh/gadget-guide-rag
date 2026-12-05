# GadgetGuide: presentation script (5 minutes)

Group 2 · Section A · Consumer Electronics · Mon 7 Dec 2026, 10:00

**How to use this:** read the **Say** lines almost as they are; they're short on purpose and match what's on the slide.
**Extra** lines are only if there's time or someone asks. The timer is strict, so skip the extras if you're behind.

| Who | Slides | Time |
|---|---|---|
| Aryan | 1 Title, 2 Problem | 0:00 - 0:50 |
| Mark | 3 Dataset, 4 Pipeline | 0:50 - 1:55 |
| Saiansh | 5 Why these choices, 6 Prompt iteration | 1:55 - 2:50 |
| Laksh | 7 Live demo, 8 Testing | 2:50 - 4:20 |
| Sachit | 9 Error analysis, 10 Recommendation | 4:20 - 5:00 |

**Before we start (Laksh):** app open at https://gadgetguide-group2.streamlit.app in a second tab (wake it at
9:00), chat cleared, laptop charged, screenshots ready as backup.

---

## Slide 1 · Title · Aryan · 15 sec

**Say:**
"Good morning. We're Group 2, and our industry is consumer electronics.
We built GadgetGuide: a chatbot that answers questions about electronics using only real product data.
It shows where every answer comes from, and if the data can't answer something, it says so instead of guessing."

---

## Slide 2 · Problem · Aryan · 35 sec

**Say:**
"When you shop for electronics online, there are hundreds of listings that look almost the same.
Many people now just ask a chatbot, but normal chatbots answer from memory, so prices and specs can be old or simply made up, and there's no source to check.
Our company is Amazon's electronics store, and our users are shoppers, mostly students and first-time buyers.
To prove the problem, we took 10 random products from our data and asked plain Gemini their price.
It got only 1 right: it refused 6 times and guessed wrong 3 times.
GadgetGuide got all 10 right, with the listing as proof.
Over to Mark for the data."

**Extra:** "One wrong guess was $29.99 for a product listed at $54.99. It sounds believable, and that's the danger."

---

## Slide 3 · Dataset · Mark · 30 sec

**Say:**
"Our data is Amazon Reviews 2023, a public research dataset from UC San Diego with real Amazon listings.
We streamed about 264,000 electronics listings.
We kept only products with a title, features, a price and at least 300 ratings: about 21,000.
Then we took the most-rated products in 16 categories, so the catalogue is balanced: 1,882 products.
Those were split into 5,619 chunks for search."

**Extra:** "Our first pull had junk like trade-in promos and warranty plans, so we switched to a list of real product categories." · "Prices are in US dollars as listed; the bot never converts them."

---

## Slide 4 · Pipeline · Mark · 35 sec

**Say (left to right):**
"This is our full RAG pipeline.
**Chunk:** each product is cut into pieces of about 800 characters with 120 overlap, and every piece starts with the product's name, brand, price and rating, so every chunk knows which product it belongs to.
**Embed:** each chunk becomes a vector of 384 numbers using the bge-small model, running on our own machine.
**Store:** the vectors go into FAISS, and we search with cosine similarity.
**Retrieve:** we pull the top 40 chunks, keep the best one per product, and pass 5 products on. If you say 'under 50 dollars', it filters by price.
**Gate:** if even the best match is weak, below 0.60, we decline straight away.
**Generate:** Gemini writes the answer only from those 5 sources and cites them.
Saiansh will explain why we chose these."

**Extra:** "The gate and the prompt are two layers that stop hallucination."

---

## Slide 5 · Why these choices · Saiansh · 25 sec

**Say:**
"Quickly, why each choice.
The product header on every chunk means every answer can be traced back to a product.
bge-small is free, runs on our machine, and does better than MiniLM on retrieval benchmarks.
With only 5,600 vectors, exact search in FAISS is instant, and we don't need a database server.
We pick 5 different products instead of 5 raw chunks, so you get real options.
The gate is free and predictable, and the prompt catches the tricky questions."

**Extra:** "We use Gemini's default temperature, because at 0.1 the new Gemini model stopped in the middle of answers."

---

## Slide 6 · Prompt iteration · Saiansh · 30 sec

**Say:**
"We didn't stop at the first prompt. We tested four versions on the same 26 questions.
Version 1 just said 'use the context'. It never refused anything, and even chatted about Delhi weather. 65% correct.
Version 2: use only the sources, cite them, otherwise say NOT_IN_DATA. 81%.
Version 3 added strict rules, but it became too strict and refused questions it could answer. 77%.
Version 4: answer the part you can, and refuse only when nothing is relevant. 88%, and every bad question was still refused.
Over to Laksh for the live demo."

---

## Slide 7 · Live demo · Laksh · 60 sec

**Do:** switch to the app tab. Type these three questions (or click the example buttons).

1. **"Which wireless earbuds under $50 have the best rating?"**
   Say: "It found earbuds under 50 dollars, with ratings and prices, and every line has a number like [3].
   If I open source 3, that's the exact listing it used."
2. **"Compare Kindle e-readers in the catalogue"**
   Say: "Comparisons work too, and they're cited the same way."
3. **"What is the price of the iPhone 17 Pro in India?"**
   Say: "This isn't in our data, so it clearly declines, and shows the closest matches it found but didn't use."

**If Wi-Fi fails:** "We'll use the screenshot on this slide." Point at the screenshot and explain the same things.

**Extra:** switch on "Show retrieval details" to show the similarity score and the price filter.

---

## Slide 8 · Testing · Laksh · 30 sec

**Say:**
"We tested 26 different questions: spec lookups, budget questions, comparisons, casual wording, off-topic questions and trick questions.
Retrieval found the right type of product 94% of the time.
It made the right call, answer or decline, 88% of the time.
It declined 100% of off-topic and trick questions, and every answer had valid citations.
Sachit will cover what went wrong."

**Extra:** "One of our test labels was wrong: there's no Ring doorbell in the data, so declining was correct.
The real score is 92%." · "Faithfulness is checked by rules: every price in an answer must appear in its sources."

---

## Slide 9 · Error analysis · Sachit · 25 sec

**Say:**
"Here's what failed and why.
Prompt version 3 refused too much, and version 4 fixed it.
'Cheap AA batteries' and 'power banks' failed because search pulled chargers and travel adapters. That's a retrieval problem, and the fix is hybrid search: keywords plus vectors.
It once called on-ear headphones 'earbuds', and the fix is a product-type filter.
And one 'failure' was actually our own wrong test label."

**Extra:** "Both real failures were retrieval, not the LLM. Most bad RAG answers come from bad retrieval."

---

## Slide 10 · Recommendation · Sachit · 15 sec

**Say:**
"Our recommendation: GadgetGuide is ready for spec, price and rating questions. It never answered an off-topic question, and every price matched the data.
Next, we'd add hybrid search, chat memory and customer reviews.
While building, we also caught AI mistakes, like Gemini quietly switching versions, and fixed them.
Thank you, we're happy to take questions."

---

## Q&A: who answers what

| Topic | First answer | Backup |
|---|---|---|
| Problem, users, company, baseline test | Aryan | Laksh |
| Dataset, chunking, embeddings, FAISS, cosine | Mark | Laksh |
| Design choices, prompts v1-v4, temperature | Saiansh | Laksh |
| Demo, Streamlit, deployment, test metrics | Laksh | Sachit |
| Failures, hybrid search, next steps | Sachit | Laksh |

Everyone: read `VIVA_PREP.md`. The viva is individual and about RAG.
