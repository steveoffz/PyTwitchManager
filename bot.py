import asyncio
import json
from twitchio.ext import commands

class Bot(commands.Bot):
    def __init__(self):
        self.config_path = "config.json"
        self.locales_path = "locales.json"
        self.config = self.load_json(self.config_path)
        self.locales = self.load_json(self.locales_path)

        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        super().__init__(
            token=self.config["bot_token"],
            prefix=self.config["prefix"],
            initial_channels=[self.config["channel"]],
            loop=loop
        )
        self.message_count = 0
        self.chat_active = asyncio.Event()

    def load_json(self, path: str) -> dict:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_config(self):
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)

    def t(self, key: str, **kwargs) -> str:
        lang = self.config.get("language", "en")
        text = self.locales.get(lang, self.locales["en"]).get(key, key)
        return text.format(**kwargs) if kwargs else text

    async def event_ready(self):
        print(self.t("bot_started", nick=self.nick))
        asyncio.create_task(self.reminder_loop())

    async def event_message(self, message):
        if message.echo:
            return

        self.message_count += 1
        if self.message_count >= self.config["reminder"]["min_messages"]:
            self.chat_active.set()

        clean_text = message.content.lower()
        replacements = {
            '3': 'з', '0': 'о', '4': 'ч', '1': 'и', 'a': 'а', 'b': 'в',
            'e': 'е', 'k': 'к', 'm': 'м', 'h': 'н', 'o': 'о', 'p': 'р',
            'c': 'с', 't': 'т', 'x': 'х', 'y': 'у'
        }
        for b, g in replacements.items():
            clean_text = clean_text.replace(b, g)
        clean_text = "".join([c for c in clean_text if c.isalpha()])

        if any(w in clean_text for w in self.config["banned_words"]):
            try:
                users_list = await self.fetch_users(names=[message.channel.name])
                if users_list:
                    u = users_list[0]
                    await self._http.request(
                        method="DELETE",
                        path="/moderation/chat/messages",
                        params={
                            "broadcaster_id": str(u.id),
                            "moderator_id": str(u.id),
                            "message_id": str(message.id)
                        },
                        token=self.config["streamer_token"]
                    )
            except Exception as e:
                print(f"Delete error: {e}")
            return

        await self.handle_commands(message)

    async def event_command_error(self, ctx, error):
        if isinstance(error, commands.CommandNotFound):
            return
        if isinstance(error, commands.MissingRequiredArgument) and ctx.command.name in ['игра', 'game']:
            await ctx.send(self.t("fill_args", user=ctx.author.name))

    async def send_repeated(self, ctx, text, count_str):
        count = 1
        if (ctx.author.is_mod or ctx.author.name.lower() == ctx.channel.name.lower()) and count_str:
            try:
                count = min(int(count_str), 15)
            except ValueError:
                pass
        for _ in range(count):
            await ctx.send(text)
            if count > 1:
                await asyncio.sleep(0.3)

    # --- ПЕРЕКЛЮЧЕНИЕ ЯЗЫКА ---
    @commands.command(name='lang')
    async def lang_command(self, ctx, new_lang: str = ""):
        if not (ctx.author.is_mod or ctx.author.name.lower() == ctx.channel.name.lower()):
            await ctx.send(self.t("only_mod"))
            return
        new_lang = new_lang.lower()
        if new_lang in self.locales:
            self.config["language"] = new_lang
            self.save_config()
            await ctx.send(self.t("lang_changed"))

    # --- КОМАНДЫ С ССЫЛКАМИ ---
    @commands.command(name='дс', aliases=['discord'])
    async def ds_command(self, ctx, c: str = None):
        await self.send_repeated(ctx, f'{self.config["links"]["discord"]} @{ctx.author.name}', c)

    @commands.command(name='стим', aliases=['steam'])
    async def steam_command(self, ctx, c: str = None):
        await self.send_repeated(ctx, f'@{ctx.author.name} {self.config["links"]["steam"]}', c)

    @commands.command(name='ютуб', aliases=['youtube'])
    async def youtube_command(self, ctx, c: str = None):
        await self.send_repeated(ctx, f'@{ctx.author.name} {self.config["links"]["youtube"]}', c)

    @commands.command(name='роблокс', aliases=['roblox'])
    async def roblox_command(self, ctx, c: str = None):
        await self.send_repeated(ctx, f'@{ctx.author.name} {self.config["links"]["roblox"]}', c)

    # --- УПРАВЛЕНИЕ СТРИМОМ ---
    @commands.command(name='игра', aliases=['game'])
    async def game_command(self, ctx, *, new_game: str):
        if not (ctx.author.is_mod or ctx.author.name.lower() == ctx.channel.name.lower()):
            return
        try:
            games_list = await self.fetch_games(names=[new_game.strip()])
            users_list = await self.fetch_users(names=[ctx.channel.name])
            if games_list and users_list:
                g = games_list[0]
                u = users_list[0]
                await self._http.patch_channel_modify(
                    token=self.config["streamer_token"],
                    broadcaster_id=str(u.id),
                    game_id=str(g.id)
                )
                await ctx.send(self.t("game_changed", game=g.name))
        except Exception as e:
            print(f"Game update error: {e}")

    # --- АВТО-НАПОМИНАНИЯ ---
    async def reminder_loop(self):
        while True:
            await self.chat_active.wait()
            await asyncio.sleep(self.config["reminder"]["interval_seconds"])
            ch = next((c for c in self.connected_channels if c.name.lower() == self.config["channel"].lower()), None)
            if ch:
                await ch.send(self.t("reminder", link=self.config["links"]["discord"]))
            self.message_count = 0
            self.chat_active.clear()

if __name__ == "__main__":
    bot = Bot()
    try:
        bot.run()
    except KeyboardInterrupt:
        print("\nBot stopped.")
