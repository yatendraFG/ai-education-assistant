# quick_test.py (root me, temporary — baad me delete kar dena)
from pathlib import Path
from config import DOCUMENTS_DIR

DOCUMENTS_DIR.mkdir(exist_ok=True)

Path(DOCUMENTS_DIR / "ml_basics.txt").write_text("""
Deep Learning Basics

Deep learning is a subset of machine learning that uses neural networks 
with multiple layers. Each layer learns increasingly abstract features.

Common architectures include CNNs for image processing, RNNs for sequential 
data like text and time-series, and Transformers for both.

Neural networks require large datasets and significant compute (GPUs). 
Training involves forward pass, loss calculation, and backpropagation.

Supervised Learning

Supervised learning uses labeled data. Common algorithms include linear 
regression for continuous outputs, decision trees for classification, 
and support vector machines for margin-based classification.

Unsupervised Learning

Unsupervised learning finds patterns in unlabeled data. Examples include 
clustering (K-means, DBSCAN) and dimensionality reduction (PCA, t-SNE).
""", encoding="utf-8")

print("✅ Sample document created")