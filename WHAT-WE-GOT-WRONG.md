# What we got wrong

Except where it says otherwise, every error below was in a working draft of this page in December 2026. Two independent AI reviewers, who had not built it, caught them: one checked the figures against the sources, the other tried to break the code. They are here because how a mistake was caught teaches more than the finished page.

## Claims

**"The best AI finishes only 41% of freelance projects."** Out of date by four days. We read the scores from a copy, and the test's owners had already published 53%. The page now reads the owners' leaderboard too. *Lesson: a copy of a source is a source with a delay you can't see.*

**"OpenAI and Anthropic's sales are 6.5 times as high."** Too high: about 5 times. Companies report sales every few months. We compared a fresh figure with a year-earlier one that was itself almost four months old. The page now assumes steady growth between reports. *Lesson: when you divide two numbers, check the date on both.*

**"3 of 5 point to AI's effect."** We couldn't know that. Workers' share of output, one of the three, was falling long before AI. The page now says they moved the way AI would push them, and that nothing here shows cause. *Lesson: a trend that fits your story may be older than your story.*

**"Google alone owns about 25%."** True of December 2025, and written as if it were true today. The month is now in the headline.

**"Stopped: nothing new since April 2026."** This one went live. METR had closed its old test of how long a task AI can finish, and we took that as the end of the measure. It had published a harder replacement five weeks earlier. A reader saw one line ending before the others and asked why. *Lesson: when a source stops, look for what replaced it.*

**"17.4 hours."** METR says its test can't measure tasks above 16 hours reliably. We changed it to "over 16 h", and later moved to the harder test.

**"The one projection on the page."** There were two. One was our own.

## Code

**The wrong year-earlier record.** To compare with a year ago we allowed 11 days either way. For a "best so far" chart, that let in records set after the anniversary, and turned a 17-fold rise into a 9-fold one. Those charts now get no leeway.

**A record that stopped would have counted as growth for ever.** We measured the year back from the last record, not from today. With no new record for a year, the page would still have said "5 of 5 scores rose in a year".

**Months were labelled one early.** Figures dated the first of a month slipped into the month before.

**A frozen source looked alive.** Our World in Data moved its emissions file and archived the old one in December. The old address kept answering, so our script kept reporting success.

**A single wild figure would have got through.** The checks looked for changes in past figures, not for a newest figure that made no sense. A life expectancy of 95 passed. Now a newest reading that jumps far more than ever before is refused, until a person lets it in.

**A failed build would have looked like a success.** The weekly job sent its output through a pipe, which hid the failure.
