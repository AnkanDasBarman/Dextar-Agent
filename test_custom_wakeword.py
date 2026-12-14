from openwakeword.model import Model


def main():
    print("Loading Hey Dexter model...")
    model = Model(
        wakeword_models=["models/hey_dexter.onnx"],
        inference_framework="onnx",
    )
    print("Hey Dexter model loaded successfully!")
    print("Available models:", list(model.models.keys()))


if __name__ == "__main__":
    main()
