# eval_questions.py (root me)
EVAL_QUESTIONS = [
    # (question, expected_keywords, should_answer)
    ("What is deep learning?", ["neural", "layers", "subset"], True),
    ("Explain supervised learning.", ["labeled", "regression", "classification"], True),
    ("What is unsupervised learning?", ["unlabeled", "clustering", "PCA"], True),
    ("What algorithms are used in unsupervised learning?", ["k-means", "pca", "dbscan"], True),
    ("What are CNNs used for?", ["image", "cnn"], True),
    ("What is backpropagation?", [], False),
    # Negative tests
    ("Who is the Prime Minister of India?", [], False),
    ("What is the capital of France?", [], False),
    ("Who won the 2023 World Cup?", [], False),
    ("What is quantum computing?", [], False),
    ("What is Bitcoin price?", [], False),
    ("What is Python?", [], False),  # not in our docs
]