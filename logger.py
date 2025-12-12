import logging
from rich.console import Console

console = Console()

class Logger:
    def __init__(self, level=logging.INFO):
        self.logger = logging.getLogger('ophtho_scraper')
        self.logger.setLevel(level)
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.console = console

    def info(self, msg):
        self.console.print(f"[green]INFO:[/green] {msg}")
        self.logger.info(msg)

    def warning(self, msg):
        self.console.print(f"[yellow]WARNING:[/yellow] {msg}")
        self.logger.warning(msg)

    def error(self, msg):
        self.console.print(f"[red]ERROR:[/red] {msg}")
        self.logger.error(msg)

    def debug(self, msg):
        self.console.print(f"[blue]DEBUG:[/blue] {msg}")
        self.logger.debug(msg)