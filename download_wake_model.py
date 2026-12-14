from openwakeword.utils import download_models


def main():
    print("Downloading Hey Jarvis wake-word model...")
    download_models(model_names=["hey_jarvis_v0.1"])
    print("Wake-word model download completed!")


if __name__ == "__main__":
    main()
