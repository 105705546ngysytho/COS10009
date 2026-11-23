import os
import subprocess
import input_functions


GENRES = ["Rock", "Pop", "Jazz", "Classical", "Other"]


class Track:
    def __init__(self, name, location):
        self.name = name
        self.location = location


class Album:
    def __init__(self, artist, title, year, genre, tracks):
        self.artist = artist
        self.title = title
        self.year = year
        self.genre = genre
        self.tracks = tracks


def read_tracks(file, count):
    tracks = []
    i = 0

    while i < count:
        name = file.readline().strip()
        location = file.readline().strip()

        tracks.append(Track(name, location))
        i += 1

    return tracks


def read_album(file):
    artist = file.readline().strip()
    title = file.readline().strip()
    year = int(file.readline().strip())
    genre = int(file.readline().strip())
    track_count = int(file.readline().strip())

    tracks = read_tracks(file, track_count)

    return Album(artist, title, year, genre, tracks)


def read_albums(filename):
    albums = []

    try:
        with open(filename, "r") as file:
            count = int(file.readline().strip())

            i = 0
            while i < count:
                album = read_album(file)
                albums.append(album)
                i += 1

        print("Albums loaded successfully.")

    except FileNotFoundError:
        print("Error: File not found.")

    return albums


def display_genres():
    print("\nGenres:")

    i = 0
    while i < len(GENRES):
        print(f"{i + 1}. {GENRES[i]}")
        i += 1


def genre_name(genre):
    if genre >= 1 and genre <= len(GENRES):
        return GENRES[genre - 1]

    return "Unknown"


def display_album(album):
    print(f"Artist: {album.artist}")
    print(f"Title: {album.title}")
    print(f"Year: {album.year}")
    print(f"Genre: {genre_name(album.genre)}")
    print(f"Number of tracks: {len(album.tracks)}")


def display_albums(albums):
    if len(albums) == 0:
        print("No albums available.")
        return

    print("\n--- Albums ---")

    i = 0
    while i < len(albums):
        print(f"\nAlbum {i + 1}")
        display_album(albums[i])
        i += 1


def display_tracks(album):
    print(f"\nTracks in {album.title}:")

    i = 0
    while i < len(album.tracks):
        print(f"{i + 1}. {album.tracks[i].name}")
        i += 1


def play_track(track):
    print(f"\nPlaying: {track.name}")

    if not os.path.isfile(track.location):
        print(f"Audio file not found: {track.location}")
        return

    try:
        subprocess.run(["afplay", track.location], check=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        print("Unable to play this track.")


def play_album(albums):
    if len(albums) == 0:
        print("No albums available.")
        return

    display_albums(albums)

    number = input_functions.read_int_in_range(
        "\nSelect an album number: ",
        0,
        len(albums) + 1
    )

    album = albums[number - 1]

    display_tracks(album)

    if len(album.tracks) == 0:
        print("This album has no tracks.")
        return

    track_number = input_functions.read_int_in_range(
        "\nSelect a track number: ",
        0,
        len(album.tracks) + 1
    )

    track = album.tracks[track_number - 1]
    play_track(track)


def update_album(albums):
    if len(albums) == 0:
        print("No albums available.")
        return

    display_albums(albums)

    number = input_functions.read_int_in_range(
        "\nEnter album number to update: ",
        0,
        len(albums) + 1
    )

    album = albums[number - 1]

    print("\nWhat would you like to update?")
    print("1. Title")
    print("2. Genre")

    choice = input_functions.read_int_in_range(
        "Enter your choice: ", 0, 3
    )

    if choice == 1:
        new_title = input_functions.read_string(
            "Enter new title: "
        )
        album.title = new_title

    elif choice == 2:
        display_genres()

        new_genre = input_functions.read_int_in_range(
            "Select new genre: ",
            0,
            len(GENRES) + 1
        )

        album.genre = new_genre

    print("\n--- Updated Album ---")
    display_album(album)

    input("\nPress Enter to return to the main menu...")


def display_menu():
    print("\n--- Music Player ---")
    print("1. Read in Albums")
    print("2. Display Albums")
    print("3. Select an Album to play")
    print("4. Update an existing Album")
    print("5. Exit the application")


def main():
    albums = []
    choice = 0

    while choice != 5:
        display_menu()

        choice = input_functions.read_int_in_range(
            "Enter your choice: ", 0, 6
        )

        if choice == 1:
            albums = read_albums("albums.txt")

        elif choice == 2:
            display_albums(albums)

        elif choice == 3:
            play_album(albums)

        elif choice == 4:
            update_album(albums)

        elif choice == 5:
            print("Goodbye!")


if __name__ == "__main__":
    main()