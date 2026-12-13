"""Load the trained model and predict for the web application."""
import warnings

import joblib
import sklearn

from ml.features import build_features, decide
from ml.train_model import MODEL_PATH, main as train

_bundle = None


def get_bundle():
    """Load the model once. Retrain if it is missing or from another sklearn version."""
    global _bundle
    if _bundle is None:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                bundle = joblib.load(MODEL_PATH)
            if bundle["sklearn_version"] != sklearn.__version__:
                raise ValueError("model was saved by a different scikit-learn version")
        except Exception as error:  # missing / incompatible file
            print(f"Training a fresh model ({error})")
            train()
            bundle = joblib.load(MODEL_PATH)
        _bundle = bundle
    return _bundle


def predict(total_classes, classes_held, absences, required_pct):
    """Return {risk, probabilities} or None when there is no data to judge yet."""
    if classes_held <= 0 or total_classes <= 0:
        return None
    bundle = get_bundle()
    features = build_features(total_classes, classes_held, absences, required_pct)
    probs = bundle["model"].predict_proba([features])[0]
    labels = bundle["labels"]
    return {
        "risk": labels[decide(probs, bundle["at_risk_threshold"], bundle["safe_threshold"])],
        "probabilities": {label: round(float(p), 4) for label, p in zip(labels, probs)},
    }
