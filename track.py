
class Track:
    def __init__(self, name: str, location: str) -> None:
        self.name = name
        self.location = location


def read_track(a_file) -> Track:
    name = a_file.readline().strip()
    location = a_file.readline().strip()
    return Track(name, location)


def print_track(track: Track) -> None:
    print("Track name: " + track.name)
    print("Track location: " + track.location)


def main() -> None:
    with open("track.txt", "r") as a_file:
        track = read_track(a_file)
        print_track(track)



if __name__ == "__main__":
    main()