SCRIPT = {
 "1": [
  "Hello. In this short demo I'll walk you through my sentiment-analysis work on reviews of Sharia-compliant hotels.",
  "The aim is practical: go from what guests write, to what they talk about, how they feel about each part of their stay, and which improvements a hotel should fund first.",
  "One note before we start. The final results of this project are confidential and are still being reviewed for improvement. So what you'll see here are the methods, the standard I follow, and small working demos."
 ],
 "2": [
  "Here is the pipeline.",
  "First, data collection. The Google Places API returns only five reviews per hotel, so I built a Selenium scraper for Google Maps. The first scrape gave twenty-two thousand reviews of sixteen hotels. The current corpus has about sixty-eight thousand cleaned comments from eighty-two hotels.",
  "Second, cleaning, which I built step by step as one scikit-learn transformer: encoding repair, emoji converted to words, contractions expanded, links and HTML removed, tokenization, spell correction, stop words removed while keeping negations, lemmatization, and translation of non-English comments with a large language model.",
  "I keep negations on purpose. If you drop the word not, room not clean becomes room clean, and the sentiment flips."
 ],
 "3": [
  "Two details in this part matter a lot.",
  "Spell correction with a general English dictionary changed words like staycation into starvation, and hotel names into ordinary words. So I adapted it to the domain with protected words and repair rules. On a judged sample, the share of correct changes went from thirty-six and a half percent to eighty-five percent.",
  "For aspects, I use TF-IDF features, LDA and BERTopic with sentence embeddings, and I check the topics with coherence, silhouette, topic diversity and a density-based cluster validity score.",
  "For labels, VADER gives a lexicon baseline against the star ratings. Then k-means on TF-IDF vectors picks the most representative comments for manual labelling, and the labels grow in rounds: forty, two hundred, one thousand, five thousand, twenty-five thousand."
 ],
 "4": [
  "What makes this domain special is the Syariah side.",
  "The codebook defines thirteen subaspects, from halal food assurance and prayer spaces to ablution, prayer-time help and privacy.",
  "And one rule matters: a hotel name, or the word Syariah on its own, is not evidence. The guest has to actually describe the service."
 ],
 "5": [
  "Now the part I'm developing: LLM-based sentiment analysis.",
  "A large language model is powerful, but it can also make things up. So I follow a standard. The task is defined as in the SemEval aspect-based sentiment benchmarks. The model must answer in a fixed JSON format, from a fixed list of aspects, and every aspect needs an exact quote from the review, so each label can be checked.",
  "On top of that: temperature zero, a logged model version, several samples with a majority vote, and a human gold standard before any accuracy is claimed."
 ],
 "6": [
  "Here's how it works on three small examples.",
  "The prayer room is clean, but breakfast has no halal label. The model splits this into a positive prayer-space aspect and a negative halal-food aspect. So one review leads to two different actions.",
  "In the second example, one of three answers was not valid JSON, so it was dropped. And in the third, one answer wrongly tagged the hotel name as halal food, and the other two answers out-voted it."
 ],
 "7": [
  "Next, cost-optimised weighted learning.",
  "Errors don't cost the same. If missing a halal-compliance complaint costs more than a false alarm, that class should get more weight. I don't guess the weight. I try a grid and pick the one with the lowest error cost, measured out of fold.",
  "The same idea works for markets. A headline like O-PEC plus signals deeper cuts as demand outlook weakens carries a bullish supply signal and a bearish demand signal. Scored separately and weighted by the cost of a wrong decision, it becomes a useful feature for a price forecast."
 ],
 "8": [
  "Finally, the decision layer.",
  "Each possible improvement has a cost and an expected gain, based on how often guests complain about that aspect and how much it moves the rating. A knapsack model then picks the best set within the budget.",
  "The numbers here are illustrative. But the chain is general, and it works for retail, banking, telecom and healthcare as well as hotels."
 ],
 "9": [
  "To close: this is ongoing research. The final results are confidential and still under review for improvement, so I show methods and demos rather than accuracy figures.",
  "The code and the full description are in the GitHub repository. Thank you for watching."
 ]
}
SCRIPT = {int(k): v for k, v in SCRIPT.items()}
