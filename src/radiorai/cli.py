import click
import httpx
import subprocess
from dataclasses import dataclass
from typing import Optional
from rich.console import Console
from art import text2art 
console = Console(highlight=False)

# --- Configuration & Constants ---
BASE = "https://www.raiplaysound.it"

STREAM_URLS = {
    "Rai Radio 1": "https://icestreaming.rai.it/1.mp3",
    "Rai Radio 2": "https://icestreaming.rai.it/2.mp3",
    "Rai Radio 3": "https://icestreaming.rai.it/3.mp3",
    "Rai Isoradio": "https://icestreaming.rai.it/isoradio.mp3",
    "Rai Radio 3 Classica": "https://icestreaming.rai.it/5.mp3",
    "Rai Radio GR Parlamento": "https://icestreaming.rai.it/grparlamento.mp3",
    "Rai Radio Techete": "https://icestreaming.rai.it/techete.mp3",
    "Rai Radio Kids": "https://icestreaming.rai.it/kids.mp3",
    "Rai Radio Live Napoli": "https://icestreaming.rai.it/livenapoli.mp3",
    "Rai Radio Tutta Italiana": "https://icestreaming.rai.it/tuttaitaliana.mp3",
    "Rai Radio 1 Sport": "https://icestreaming.rai.it/13.mp3",
    "No Name Radio": "https://icestreaming.rai.it/15.mp3",
    "Rai Radio Südtirol": "http://radiobzlive.rai.it/RAIBZ_Livestream",
    "Rai Radio Trst A": "https://raievent9-live.akamaized.net/hls/live/619188/raievent9/raievent9/playlist.m3u8",
}

# --- Data Models ---
@dataclass
class NowPlaying:
    channel: str
    program: str
    episode_title: str
    description: str
    time_interval: str
    is_live: bool = True
    audio_url: Optional[str] = None
    book_title: Optional[str] = None

    @classmethod
    def from_api(cls, data: dict) -> "NowPlaying":
        current = data["current"]
        detail = data.get("detail")
        
        channel = current.get("channel", {}).get("name", "")
        program = current.get("name", "")
        episode_title = current.get("episode_title", "")
        description = current.get("description", "")
        time_interval = current.get("time_interval", "")
        
        is_live = not current.get("has_audio", False)
        book_title = None
        audio_url = None
        
        if detail:
            cards = detail.get("block", {}).get("cards", [])
            if cards:
                card = cards[0]
                card_title = card.get("episode_title") or card.get("toptitle")
                
                # If live data is sparse, supplement from detail card
                if not episode_title or (card_title and episode_title.lower() == card_title.lower()):
                    if not episode_title:
                        episode_title = card_title
                    if not description:
                        description = card.get("description", "")
                    book_title = card.get("toptitle")
                    audio_url = card.get("audio", {}).get("url")
                elif not is_live:
                    episode_title = episode_title or card_title
                    description = description or card.get("description", "")
                    book_title = card.get("toptitle")
                    audio_url = card.get("audio", {}).get("url")

        return cls(
            channel=channel,
            program=program,
            episode_title=episode_title,
            description=description,
            time_interval=time_interval,
            is_live=is_live,
            audio_url=audio_url,
            book_title=book_title,
        )

# --- API Logic ---

client = httpx.Client(base_url=BASE, timeout=10)

def get_on_air() -> dict:
    return client.get("/palinsesto/onAir.json").json()

def get_program_detail(path_id: str) -> dict:
    return client.get(path_id).json()

def get_channel_now(channel: str) -> dict:
    data = get_on_air()
    ch = next((x for x in data["on_air"] if x["channel"] == channel), None)
    if ch is None:
        raise ValueError(f"Channel '{channel}' not found")
    current = ch["currentItem"]
    path = current.get("program", {}).get("path_id")
    detail = get_program_detail(path) if path else None
    return {"current": current, "next": ch.get("nextItem"), "detail": detail}

# --- CLI Commands ---
@click.group()
@click.option("--no-banner", is_flag=True, default=False, help="Do not print the banner")
def cli(no_banner):
    """Rai Radio CLI"""
    if not no_banner:
        console.print(f"[bold green]{text2art('radiorai')}[/bold green]")
    pass

@cli.command()
@click.option("--channel", "-c", default=None, metavar="NAME|NUMBER", help="Channel name or number (e.g. 3 or 'Rai Radio 3')")
def now(channel):
    """Show what's playing now
    
    If no channel is given, lists all channels and prompts for one.

    Examples:

        radiorai now -c 3

        radiorai now -c "Rai Radio 3"

    """
    if channel is None:
        print_channels()
        channel = click.prompt("\nChannel number")
    
    channel = resolve_channel(channel)
    try:
        data = get_channel_now(channel)
        np = NowPlaying.from_api(data)
        
        console.print(f"[bold]{np.channel}[/bold] — {np.time_interval}")
        console.print(f"[green]{np.program}[/green]")
        
        if np.episode_title and (not np.program or np.episode_title.lower() != np.program.lower()):
            console.print(f"[italic]{np.episode_title}[/italic]")
        if np.book_title and (not np.episode_title or np.book_title.lower() != np.episode_title.lower()):
            console.print(f"[yellow]{np.book_title}[/yellow]")
        
        if np.description:
            console.print()
            if " // " in np.description:
                tracks = np.description.split(" // ")
                for track in tracks:
                    console.print(f"  • {track.strip()}")
            else:
                console.print(np.description)
        
        next_item = data.get("next", {})
        if next_item:
            console.print(f"\n[dim]Next: {next_item.get('name')} ({next_item.get('time_interval')})[/dim]")

    except httpx.HTTPError as e:
        console.print(f"[red]Network error: {e}[/red]")
    except ValueError as e:
        console.print(f"[red]{e}[/red]")  # channel not found

def print_channels():
    data = get_on_air()
    for i, ch in enumerate(data["on_air"], 1):
        name = ch["channel"]
        current = ch["currentItem"].get("name", "Unknown")
        console.print(f"[dim]{i:2}.[/dim] [bold]{name:25}[/bold] [green]{current}[/green]")

@cli.command()
def channels():
    """List all available channels with current program"""
    try:
        print_channels()
    except Exception as e:
        console.print(f"[red]Error fetching channels: {e}[/red]")

def resolve_channel(channel: str) -> str:
    """Accept a channel name or number, return the channel name"""
    if channel.isdigit():
        data = get_on_air()
        channels = [ch["channel"] for ch in data ["on_air"]]
        index = int(channel) - 1
        if index < 0 or index >= len(channels):
            raise ValueError(f"Channel number {channel} out of range (1-{len(channels)})")
        return channels[index]
    return channel

@cli.command()
@click.option("--channel", "-c", default=None, help="Channel name")
def play(channel):
    """Play the radio channel via mpv

    If no channel is given, lists all channels and prompts for one.

    Examples:
        
        radiorai play -c 3

        radiorai play -c "Rai Radio 3"

    """
    if channel is None:
        print_channels()
        channel = click.prompt("\nChannel number")

    channel = resolve_channel(channel)
    url = STREAM_URLS.get(channel)
    if not url:
        console.print(f"[red]No stream URL found for {channel}[/red]")
        return
    
    console.print(f"Playing [bold]{channel}[/bold]...")
    console.print(f"[dim]{url}[/dim]")
    try:
        subprocess.run(["mpv", "--no-video", url])
    except FileNotFoundError:
        console.print("[red]mpv not found. Please install it to play audio.[/red]")
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    cli()

