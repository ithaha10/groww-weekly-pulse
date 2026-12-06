# Groww Review Pulse: Feedback to Product Update and Support Explainer

An n8n workflow that turns raw Google Play reviews of the **Groww** app into:

1. a structured weekly internal product pulse (≤250 words), and
2. a standardized, facts-only explainer for the fee users are most confused about (**DP charges**),

then, after a human approval step, appends both to a Google Doc and creates a Gmail draft (no auto-send).

**Data:** 2,677 Google Play reviews, 13 Sep to 5 Dec 2026 (about 12 weeks), after removing reviews under 5 words.

---

## What fee issue was identified from the reviews

**Fee issue: DP charges (depository participant charges).**

Users do not understand what the charge is, or say it is not shown at sell time. Four reviews across four months (Sep, Oct, Nov, Dec) show this confusion, so it is a small but consistent signal. It is not the largest complaint by volume. Brokerage dominates by volume, but those reviews are mostly price complaints ("too high"), not confusion.

Evidence quotes (verbatim from the CSV, typos kept):

- "I don't understand what's that groww DP charges, when there is CDSL." (4★, 2 Dec 2026)
- "not showing DP charges while selling a stock instead they just add a small text to check contract note for full charges" (1★, 20 Nov 2026)
- "DP charge ,CDSL DP charge, exchange ट्रांजेक्शन चार्ज कितना कटना है, वो कभी नही बताया जायेगा" (1★, 16 Sep 2026). *Translation:* brokerage is disclosed, but the DP charge, CDSL DP charge and exchange transaction charge are never disclosed.

Context:

- DP charges are the clearest named case of a wider complaint that total charges are not shown clearly around a trade.
- **Runner-up:** the DDPI activation charge (₹118 including GST). Four reviews mention DDPI, but only two express surprise at the charge. The other two object to being charged at all, which is a fairness complaint and not confusion. DP charges has more clear confusion evidence, so it was chosen.

---

## Workflow

Built in n8n Cloud. The nodes run in this order:

| # | Node | Purpose |
|---|------|---------|
| 1 | Manual Trigger | Starts the run |
| 2 | HTTP Request (GET, response = file) | Downloads `groww_reviews.csv` from this repo's raw GitHub URL |
| 3 | Extract From File (CSV) | Parses the CSV into one item per review |
| 4 | Code: sampling | Builds a random review sample for themes and quotes, and a separate keyword-matched fee set (charge, fee, brokerage, dp, hidden, deducted, gst, ddpi, contract note). Keeps the full review text for quote checking |
| 5 | Basic LLM Chain: review intelligence | ≤5 themes, top 3 themes, 3 quotes (one per top theme), 1 fee/charge confusion with evidence |
| 6 | Code: quote check | Checks that every quote is a real, contiguous piece of its review (ignoring case and extra whitespace). Outputs `all_quotes_verified` and `fee_is_dp` |
| 7 | Basic LLM Chain: weekly pulse | ≤250-word structured pulse from the verified JSON |
| 8 | Code: word count | Outputs `word_count` and `within_limit` |
| 9 | Basic LLM Chain: fee explainer | ≤6 bullets, neutral, facts-only, grounded only in a FACTS block pasted into the prompt, with 2 official links |
| 10 | Code: explainer check | Checks the bullet count (≤6) and the 2 links, and adds `Last checked: <date>` |
| 11 | Code: combine | Builds the document entry and the email subject and body |
| 12 | **Gmail: Send message and wait for response (approval gate)** | Pauses the workflow until a human clicks Approve |
| 13 | Google Docs: Create / Update (Insert) | Writes the entry to the Doc |
| 14 | Gmail: Create a draft | Creates the draft email (never sends) |

**Guardrails**

- The explainer prompt only uses the FACTS block, so the model cannot supply fee numbers from memory. It is told not to state how partial fills or multiple sells in a day are charged, because the sources do not say.
- Quotes are checked in code against the CSV, so a model-invented quote is caught.

---

## Where MCP approval happens

Node 12, **"Send message and wait for response"** (Gmail, response type: Approval). It emails the full pulse and explainer to the reviewer and **pauses the workflow**. Nothing is written to the Doc and no draft is created until the Approve button in that email is clicked. Disapproving or ignoring the email stops the workflow.

The actions after approval use n8n's Gmail and Google Docs integrations. This uses a workflow tool with an approval step, which the assignment allows, and not a custom MCP server.

After approval, the workflow:

1. **Appends to the Doc** an entry with: date, top themes, identified fee issue, weekly pulse, explanation bullets, source links (and the "Last checked" date).
2. **Creates a Gmail draft** with the subject `Weekly Product Pulse + Customer Clarification — <date>`. The body has the weekly pulse and the fee explanation as a reusable support snippet. It is **not sent**.

---

## How to run

1. Open n8n (Cloud or self-hosted) and import `workflow.json` from this repo. Add your own credentials (do not commit keys):
   - a chat model (OpenRouter or Google Gemini API key),
   - Google (Gmail and Google Docs) via **Sign in with Google**. Tick all requested permissions.
2. In the **HTTP Request** node, the URL points to the raw CSV in this repo:
   `https://raw.githubusercontent.com/ithaha10/groww-weekly-pulse/refs/heads/main/groww_reviews.csv`
3. In the **Create a document** node, set the Drive to `myDrive` and the Folder to the ID of a Drive folder you own.
4. Set a maximum token cap on each model node (a few thousand is enough). Without it, some providers reject the request.
5. Click **Execute workflow**. Check the outputs of the check nodes (`all_quotes_verified: true`, `fee_is_dp: true`, `within_limit: true`).
6. Open the approval email and click **Approve**. Then open the Doc and your Gmail drafts.

**Refreshing the CSV:** `get_reviews.py` scrapes Google Play reviews (count raised to 20000 to reach back 8–12 weeks), then keeps reviews with 5 or more words and drops usernames. Replace `groww_reviews.csv` in the repo.

---

## Deliverables map

| Deliverable | Where |
|---|---|
| Demo / prototype | [add link] |
| Weekly product pulse | `outputs/weekly_pulse.md` (or the Doc) |
| Notes/Doc snippet showing the appended entry | `outputs/doc_entry.md` and screenshot |
| Email draft screenshot / text | `outputs/email_draft.png` and text |
| Reviews CSV sample | `groww_reviews_sample.csv` (50 rows). Full data: `groww_reviews.csv` |
| Source list (4–6 URLs) | below |
| Workflow export | `workflow.json` (credentials removed) |

---

## Sources (fee explainer)

1. https://groww.in/pricing/stocks: Groww pricing page (main source for the amounts)
2. https://groww.in/help/stocks/searchable/when-are-dp-charges-levied: when DP charges apply
3. https://groww.in/help/stocks,-f&o,-ipo-&-mtf/sx-margin/what-are-dp-charges-depository-participant-charges-1: what DP charges are
4. https://groww.in/help/stocks,-f&o,-ipo-&-mtf/discoverable/what-are-the-different-charges-mentioned-in-the-report: charges breakdown
5. https://www.cdslindia.com/DP/CurrentDPs.html: CDSL tariff (depository's part of the charge)
6. https://www.sebi.gov.in/legal/circulars/may-2024/investor-charter-for-depositories-and-depository-participants_83649.html: SEBI Investor Charter (regulator context and complaint escalation; it does not list fee amounts)

The fee amounts in the explainer come from source 1. Groww's older help pages state different DP amounts (for example ₹13.5 per ISIN per day, and ₹15 per scrip per day) than the current pricing page, which states a charge per sell transaction. The explainer follows the pricing page only. This mismatch may itself add to the confusion seen in the reviews.

---

## Method notes and limits

- **Theme counts are approximate.** They are the model's own estimates from a random sample plus a keyword-matched fee set, so they are not shares of all 2,677 reviews. They vary between runs. The fee-keyword set over-represents charge-related reviews, so the "charges" theme is likely inflated.
- **Models:** [add the exact model and provider used for each chain]. Free models are slower and copy quotes less reliably, which is why the quote check exists.
- **Example run (top 3 themes):** High Brokerage & Charges, App Performance & Technical Issues, Poor Customer Support. In an earlier run, withdrawal and transaction delays also appeared as a theme.
- **The pulse covers the full 12-week file.** A true weekly run would filter the input to the last 7 days.
- **Non-English quotes** are kept verbatim and followed by an English translation labelled as a translation.
- **Claims not verified:** the review that says Groww's sell screen does not show DP charges is a user claim. It was not checked in the app. Partial-fill charging is not stated in any source used, so the explainer does not describe it.
- Review text is public Google Play content. Usernames were removed from the CSV.
