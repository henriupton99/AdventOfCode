import os
import requests
import importlib.util
import pyperclip
import shutil

from pathlib import Path
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from bs4 import BeautifulSoup
from contextlib import contextmanager

console = Console()

# Repo root: lets the `aoc` command work from any directory
# src/aoc/client.py -> parents[0]=src/aoc, [1]=src, [2]=repo root
ROOT = Path(__file__).resolve().parents[2]
PKG = Path(__file__).resolve().parent

@contextmanager
def pushd(path: Path):
    """Equivalent Python to temporarly `cd`"""
    old = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(old)

class AocClient:
    BASE_URL = "https://adventofcode.com"
    SESSION_FILE = ROOT / ".aoc_session"
    TEMPLATE = PKG / "solution.py"
    USER_AGENT = "AocClient/1.0 (+https://github.com/henriupton99/AdventOfCode)"

    def __init__(self, session_token: str):
        self.session = requests.Session()
        self.session.cookies.set("session", session_token)
        self.session.headers.update({
            "User-Agent": self.USER_AGENT,
            "X-AocClient": "AocClient-Python"
        })
        self.session_token = session_token

    @staticmethod
    def day_dir(year: int, day: int) -> Path:
        return ROOT / "problems" / str(year) / f"day_{day}"

    # ===========================================================
    #                   LOGIN + TOKEN CACHE
    # ===========================================================
    @classmethod
    def load(cls):
        if cls.SESSION_FILE.exists():
            token = cls.SESSION_FILE.read_text().strip()
            return cls(token)

        console.print(Panel(
            "[bold cyan]AdventOfCode – first login[/bold cyan]\n"
            "Please input your session token (will be store/modifiable at file '.aoc_session' at any time).\n"
            "To get your session token : \n"
            "1. Go to AOC official website ([yellow]https://adventofcode.com/[/yellow]) and login to your personnal account \n"
            "2. Open the developer tools ([yellow]Cmd+Alt+I[/yellow] on macOS, [yellow]F12[/yellow] elsewhere)\n"
            "3. Chrome/Edge: tab [yellow]Application[/yellow] > Storage > Cookies > [yellow]https://adventofcode.com[/yellow]\n"
            "   Firefox: tab [yellow]Storage[/yellow] > Cookies > [yellow]https://adventofcode.com[/yellow]\n"
            "   Safari: enable the Develop menu, then Web Inspector > [yellow]Storage[/yellow] > Cookies\n"
            "4. Copy the [yellow]Value[/yellow] of the cookie named [yellow]session[/yellow] (a long hex string).\n"
            "   The cookie is HttpOnly: it never shows up in [yellow]document.cookie[/yellow] in the console,\n"
            "   only in the Application/Storage panel above.",
            title="🔑 Session token"
        ))
        token = Prompt.ask("Session token", password=True)
        cls.SESSION_FILE.write_text(token)
        return cls(token)

    def collect_day(self, year: int, day: int):
        """
        Collect day puzzle data :
        - README.md (puzzle, both parts once part 1 is solved)
        - test_input.txt (exemples)
        - real_input.txt
        - template solution
        If the day already exists, only README.md is refreshed (e.g. to get part 2).
        """
        console.rule(f"[bold green]Collect Day {day} – {year}")

        dest_day = self.day_dir(year, day)
        new_day = not dest_day.exists()
        dest_day.mkdir(parents=True, exist_ok=True)

        soup = self._fetch_puzzle_html(year, day)
        self._write_readme(soup, dest_day / "README.md")

        if new_day:
            self._extract_test_input(soup.find("article", class_="day-desc"), dest_day / "test_input.txt")
            self._fetch_real_input(year, day, dest_day / "real_input.txt")
            shutil.copy(self.TEMPLATE, dest_day / "solution.py")

        console.print("[bold green]✔ Collect done !\n")

    # ===========================================================
    #                     FETCH HTML & INPUTS
    # ===========================================================
    def _fetch_puzzle_html(self, year, day):
        url = f"{self.BASE_URL}/{year}/day/{day}"
        r = self.session.get(url)
        r.raise_for_status()
        return BeautifulSoup(r.text, "html.parser")

    def _fetch_real_input(self, year, day, dest):
        url = f"{self.BASE_URL}/{year}/day/{day}/input"
        r = self.session.get(url)
        if r.status_code == 400:
            raise RuntimeError("The session token is invalid. Please check the validity of your session token in the file '.aoc_session'")
        r.raise_for_status()
        dest.write_text(r.text.strip())
        console.print(f"[green]Real input →[/green] {dest}")

    # ===========================================================
    #                     README GENERATION
    # ===========================================================
    def _write_readme(self, soup, dest):
        """One section per <article> : part 2 appears once part 1 is solved."""
        with dest.open("w", encoding="utf-8") as f:
            for article in soup.find_all("article", class_="day-desc"):
                for sec in article:
                    if sec.name == "h2":
                        f.write(f"# {sec.get_text(strip=True)}\n\n")
                    elif sec.name == "p":
                        f.write(sec.get_text() + "\n\n")
                    elif sec.name == "pre":
                        f.write("```text\n" + sec.get_text().rstrip() + "\n```\n\n")
                    elif sec.name == "ul":
                        f.writelines(f"- {li.get_text()}\n" for li in sec.find_all("li"))
                        f.write("\n")

        console.print(f"[green]README →[/green] {dest}")

    # ===========================================================
    #                     TEST INPUT EXTRACTION
    # ===========================================================
    def _extract_test_input(self, article, dest):
        for p in article.find_all("p"):
            if "example" in p.get_text().lower():
                pre = p.find_next_sibling("pre")
                if pre:
                    dest.write_text(pre.get_text().strip())
                    console.print(f"[green]Test input →[/green] {dest}")
                    return

        console.print("[red] [WARNING] No test input found[/red]")

    # ===========================================================
    #                     RUN & SUBMIT
    # ===========================================================
    def run_solution(self, year: int, day: int, part: int, test: bool,
                     copy_to_clipboard: bool = True):

        sol_dir = self.day_dir(year, day)
        sol_file = "solution.py"

        full_path = sol_dir / sol_file
        if not full_path.exists():
            raise FileNotFoundError(f"{full_path} not found")

        # Move online to solution directory
        with pushd(sol_dir):

            spec = importlib.util.spec_from_file_location("solution", sol_file)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            Solution = module.Solution
            instance = Solution(test=test)

            result = instance.part1() if part == 1 else instance.part2()

        mode = "test" if test else "real"
        console.print(f"[bold yellow] Year :{year}\n Day :{day} \n Part :{part} ({mode} input)[/bold yellow]")
        console.print(f"[bold yellow] Output : {result} [/bold yellow]")

        if copy_to_clipboard:
            try:
                pyperclip.copy(str(result))
                console.print("[green]Result copied in clipboard ✔[/green]")
            except Exception:
                console.print("[yellow]Clipboard not available[/yellow]")

        return result

    def submit(self, year: int, day: int, part: int, answer) -> bool:
        """POST the answer; on a correct part 1, refresh README with part 2."""
        if answer is None:
            console.print("[red]Nothing to submit (solution returned None)[/red]")
            return False

        console.rule(f"[bold magenta]Submit Day {day} – {year} – Part {part}")
        r = self.session.post(f"{self.BASE_URL}/{year}/day/{day}/answer",
                              data={"level": part, "answer": str(answer)})
        r.raise_for_status()
        article = BeautifulSoup(r.text, "html.parser").find("article")
        msg = article.get_text(" ", strip=True) if article else r.text
        msg = msg.split("[Return")[0].strip()  # drop navigation link

        correct = "That's the right answer" in msg
        color = "green" if correct else "yellow" if "already complete" in msg or "too recently" in msg else "red"
        console.print(f"[{color}]{msg}[/{color}]")

        if correct and part == 1:
            self._write_readme(self._fetch_puzzle_html(year, day), self.day_dir(year, day) / "README.md")
        return correct
