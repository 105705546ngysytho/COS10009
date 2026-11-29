"""Task 9.1.3D: a GUI music player using the Pygame music mixer."""
from pathlib import Path

import pygame
from pygame import mixer

BASE_DIR = Path(__file__).resolve().parent
WIN_WIDTH = 1000
WIN_HEIGHT = 740
WHITE = (255, 255, 255)
BLACK = (15, 25, 40)
YELLOW = (255, 224, 90)


class Track:
    def __init__(self, title, location):
        self.title = title
        self.location = location


class Album:
    def __init__(self, title, artist, artwork, tracks):
        self.title = title
        self.artist = artist
        self.artwork = artwork
        self.tracks = tracks
        self.image = None


def read_value(file):
    """Read one required non-empty line, ignoring accidental blank lines."""
    for line in file:
        if line.strip():
            return line.strip()
    raise ValueError("albums.txt ended before all album data was read.")


def load_albums(filename):
    albums = []
    with open(filename, encoding="utf-8-sig") as file:
        album_count = int(read_value(file))
        if album_count < 4:
            raise ValueError("albums.txt must contain at least four albums.")
        for index in range(album_count):
            title = read_value(file)
            artist = read_value(file)
            artwork = read_value(file)
            track_count = int(read_value(file))
            if not 1 <= track_count <= 15:
                raise ValueError(f"Album {index + 1} must have 1 to 15 tracks.")
            tracks = []
            for _ in range(track_count):
                tracks.append(Track(read_value(file), read_value(file)))
            albums.append(Album(title, artist, artwork, tracks))
        if file.read().strip():
            raise ValueError("Extra data in albums.txt: check album/track counts.")
    return albums


def draw_text(screen, font, text, x, y, width, color=WHITE):
    """Keep long titles inside their own panel."""
    if font.size(text)[0] > width:
        while text and font.size(text + "...")[0] > width:
            text = text[:-1]
        text += "..."
    screen.blit(font.render(text, True, color), (x, y))


def album_rect(index):
    return pygame.Rect(20 + (index % 2) * 240,
                       65 + (index % 4 // 2) * 270, 220, 250)



#  x: int
#     y: int
#     top: int
#     left: int
#     bottom: int
#     right: int
#     topleft: Tuple[int, int]
#     bottomleft: Tuple[int, int]
#     topright: Tuple[int, int]
#     bottomright: Tuple[int, int]
#     midtop: Tuple[int, int]
#     midleft: Tuple[int, int]
#     midbottom: Tuple[int, int]
#     midright: Tuple[int, int]
#     center: Tuple[int, int]
#     centerx: int
#     centery: int
#     size: Tuple[int, int]
#     width: int
#     height: int
#     w: int
#     h: int
def track_rect(index):
    return pygame.Rect(515, 132 + index * 31, 465, 29)


class MusicPlayer:
    def __init__(self):
        pygame.display.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
        pygame.display.set_caption("Music Player - 9.1.3D")
        self.font = pygame.font.SysFont("arial", 19)
        self.title_font = pygame.font.SysFont("arial", 25, bold=True)
        self.selected_album = 0
        self.playing_album = -1
        self.playing_track = -1
        self.page = 0
        self.status = "Select an album, then click a track to play."
        self.detail = ""
        self.audio_ready = False
        try:
            mixer.init()
            self.audio_ready = True
        except pygame.error:
            self.status = "Audio device unavailable. Reopen the player after connecting audio."
        try:
            self.albums = load_albums(BASE_DIR / "albums.txt")
        except (OSError, ValueError) as error:
            self.albums = []
            self.status = "Cannot read albums.txt. Fix the file and reopen the player."
            self.detail = str(error)
        # Artwork is loaded once, rather than from disk every frame.
        for album in self.albums:
            try:
                artwork = pygame.image.load(str(BASE_DIR / album.artwork)).convert()
                # Fit the whole cover without stretching landscape/square images.
                scale = min(220 / artwork.get_width(), 200 / artwork.get_height())
                size = (max(1, round(artwork.get_width() * scale)),
                        max(1, round(artwork.get_height() * scale)))
                cover = pygame.transform.smoothscale(artwork, size)
                album.image = pygame.Surface((220, 200))
                album.image.fill((16, 43, 87))
                album.image.blit(cover, cover.get_rect(center=(110, 100)))
            except (OSError, pygame.error):
                album.image = None
        self.previous_button = pygame.Rect(20, 615, 100, 32)
        self.next_button = pygame.Rect(360, 615, 100, 32)
        self.stop_button = pygame.Rect(865, 615, 115, 32)
        self.background = pygame.Surface((WIN_WIDTH, WIN_HEIGHT))
        for y in range(WIN_HEIGHT):
            ratio = y / WIN_HEIGHT
            color = (29, int(177 - 100 * ratio), int(250 - 69 * ratio))
            pygame.draw.line(self.background, color, (0, y), (WIN_WIDTH, y))

    def stop(self):
        if self.audio_ready:
            mixer.music.stop()
        self.playing_album = -1
        self.playing_track = -1

    def play_track(self, index):
        # Stop even when the newly selected file is missing.
        self.stop()
        track = self.albums[self.selected_album].tracks[index]
        self.detail = track.location
        if not self.audio_ready:
            self.status = "Audio device unavailable. Reopen the player to try again."
            return
        location = BASE_DIR / track.location
        if not location.is_file():
            self.status = "Music file missing. Add the file shown below, then click again."
            return
        try:
            mixer.music.load(str(location))
            mixer.music.play()
        except (OSError, pygame.error):
            self.status = "Cannot play this file. Check its audio format and contents."
            return
        self.playing_album = self.selected_album
        self.playing_track = index
        self.status = "Now playing: " + track.title
        self.detail = self.albums[self.selected_album].artist

    def handle_click(self, position):
        if self.stop_button.collidepoint(position):
            self.stop()
            self.status = "Playback stopped."
            self.detail = ""
            return
        if self.previous_button.collidepoint(position) and self.page > 0:
            self.page -= 1
            return
        if self.next_button.collidepoint(position) and (self.page + 1) * 4 < len(self.albums):
            self.page += 1
            return
        for index in range(self.page * 4, min(self.page * 4 + 4, len(self.albums))):
            if album_rect(index).collidepoint(position):
                self.selected_album = index
                return
        if self.albums:
            for index in range(len(self.albums[self.selected_album].tracks)):
                if track_rect(index).collidepoint(position):
                    self.play_track(index)
                    return

    def update(self):
        if self.playing_track >= 0 and not mixer.music.get_busy():
            self.stop()
            self.status = "Track finished. Select a track to play."
            self.detail = ""

    def draw_button(self, rect, label):
        pygame.draw.rect(self.screen, (22, 62, 120), rect, border_radius=5)
        draw_text(self.screen, self.font, label, rect.x + 12, rect.y + 4, rect.width - 20)

    def draw(self):
        self.screen.blit(self.background, (0, 0))
        draw_text(self.screen, self.title_font, "Albums", 20, 20, 450)
        for index in range(self.page * 4, min(self.page * 4 + 4, len(self.albums))):
            album = self.albums[index]
            rect = album_rect(index)
            if album.image is not None:
                self.screen.blit(album.image, rect.topleft)
            else:
                pygame.draw.rect(self.screen, (221, 235, 245), (rect.x, rect.y, 220, 200))
                draw_text(self.screen, self.title_font, "No artwork", rect.x + 35, rect.y + 75, 180, BLACK)
                draw_text(self.screen, self.font, album.artwork, rect.x + 8, rect.y + 115, 204, BLACK)
            draw_text(self.screen, self.font, album.title, rect.x + 5, rect.y + 204, 210)
            draw_text(self.screen, self.font, album.artist, rect.x + 5, rect.y + 227, 210)
            if index == self.selected_album:
                pygame.draw.rect(self.screen, YELLOW, rect.inflate(6, 6), 3)
        if self.albums:
            album = self.albums[self.selected_album]
            draw_text(self.screen, self.title_font, album.title, 520, 65, 455)
            draw_text(self.screen, self.font, album.artist, 520, 100, 455)
            for index, track in enumerate(album.tracks):
                rect = track_rect(index)
                active = self.playing_album == self.selected_album and self.playing_track == index
                if active:
                    pygame.draw.rect(self.screen, YELLOW, rect, border_radius=4)
                elif rect.collidepoint(pygame.mouse.get_pos()):
                    pygame.draw.rect(self.screen, (35, 110, 180), rect, border_radius=4)
                draw_text(self.screen, self.font, f"{index + 1:02d}. {track.title}",
                          rect.x + 8, rect.y + 3, rect.width - 16, BLACK if active else WHITE)
        if len(self.albums) > 4:
            self.draw_button(self.previous_button, "Previous")
            self.draw_button(self.next_button, "Next")
            draw_text(self.screen, self.font, f"Page {self.page + 1}", 195, 621, 140)
        self.draw_button(self.stop_button, "Stop")
        pygame.draw.rect(self.screen, (16, 43, 87), (0, 665, WIN_WIDTH, 75))
        draw_text(self.screen, self.font, self.status, 20, 677, 960)
        draw_text(self.screen, self.font, self.detail, 20, 707, 960, YELLOW)
        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)
            self.update()
            self.draw()
            clock.tick(60)
        self.stop()
        pygame.quit()


def main():
    MusicPlayer().run()


if __name__ == "__main__":
    main()
