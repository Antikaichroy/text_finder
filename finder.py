import evaluate
import numpy as np
import warnings
from models import semantic_scorer
from prep_data import data_dict
from sentence_transformers import util
warnings.filterwarnings("ignore")



# load the rouge scorer once and encode the corpus once so repeated searches stay fast
rouge_scorer = evaluate.load('rouge')
_report_files = list(data_dict.keys())
_report_texts = list(data_dict.values())
_encoded_references = semantic_scorer.encode(_report_texts, convert_to_tensor = False)


def get_similar_docs(input):
    print("Caluculating Rouge Score...")
    similarity_order_rouge = rouge_scorer.compute(predictions = [input.lower()]*len(_report_texts), references = _report_texts, use_aggregator = False)

    encoded_input = semantic_scorer.encode(input, convert_to_tensor = False)

    print("Calculating Cosine Sim...")
    sim_score = np.array(util.cos_sim(encoded_input, _encoded_references)[0], dtype = np.float64)

    # now we need to set the scoring, if the sentnece is too long which means that we need to focus more on the semantics than word overlap therefore if the sentene is too long we will use semantics else word overlap
    rouge_scores = np.sum(list(similarity_order_rouge.values()), axis = 0)

    if len(input)>20:
        semantic_weight = 0.6
        rouge_weight = 0.4
    else:
        semantic_weight = 0.3
        rouge_weight = 0.7

    print("Calculating Composite Score...")

    # calculating softmax

    composite = sim_score*semantic_weight + rouge_scores*rouge_weight

    e_composite = np.exp(composite)

    softmax_comp = e_composite / np.sum(e_composite)

    sorted_indices = np.argsort(softmax_comp)[::-1]

    # rank the documents most -> least likely, keeping each one's score
    ranked_docs = [(_report_files[i], float(softmax_comp[i])) for i in sorted_indices]

    print("Done with Ordering...")

    # look for the input line inside the most likely document
    top_text = data_dict[ranked_docs[0][0]]
    query = input.split("\n")[0].strip().lower()  # documents are stored lower-cased
    exact_lines = [line.strip() for line in top_text.split("\n") if query and query in line]

    return ranked_docs[0:5], exact_lines


if __name__ == "__main__":
    print(get_similar_docs("31.8%"))