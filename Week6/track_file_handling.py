class Track:
    def __init__(self, name, location):
        self.name = name
        self.location = location


def open_file(filename):
    return open(filename, "r")


def read_track_count(file):
    return int(file.readline())


def read_track(file):
    name = file.readline().strip()
    location = file.readline().strip()
    return Track(name, location)


def read_tracks(file):
    count = read_track_count(file)
    tracks = []

    i = 0
    while i < count:
        track = read_track(file)
        tracks.append(track)
        i += 1

    return tracks


def print_track(track):
    print("Track Name: " + track.name)
    print("Track Location: " + track.location)


def print_tracks(tracks):
    i = 0
    while i < len(tracks):
        print_track(tracks[i])
        i += 1


def main():
    filename = "input.txt"
    file = open_file(filename)

    tracks = read_tracks(file)
    print_tracks(tracks)

    file.close()


if __name__ == "__main__":
    main()
