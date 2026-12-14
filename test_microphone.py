import sounddevice as sd


def main():
    print("Available audio devices:\n")
    devices = sd.query_devices()
    for index, device in enumerate(devices):
        print(
            f"{index}: {device['name']} "
            f"| Input channels: {device['max_input_channels']} "
            f"| Output channels: {device['max_output_channels']}"
        )


if __name__ == "__main__":
    main()
