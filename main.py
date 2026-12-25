import asyncio
import logging
from datetime import datetime, timedelta, timezone

import disnake
from disnake.ext import commands

from config import (
    TOKEN, CLIENT_ID,
    LOG_GUILD_ID, LOG_CHANNEL_ID,
    NOTIFY_GUILD_ID, NOTIFY_CHANNEL_ID,
    BACKUP_INVITE, NEW_GUILD_NAME, EVENT_NAME, WEBHOOK_NAME,
    EVENT_DURATION_HOURS, MARKER_CHANNELS, MESSAGES_PER_CHANNEL,
    BOT_AVATAR, BACKUP_MSG, BOT_INVITE_URL,
    GREEN, BLURPLE, RED,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
log = logging.getLogger("silenceprotect")

intents = disnake.Intents.default()
intents.guilds = True
intents.members = True
intents.message_content = True

bot = commands.InteractionBot(intents=intents)


# ============================================================
# ИНВАЙТ СЕРВЕРА
# ============================================================
async def get_guild_invite(guild: disnake.Guild) -> str:
    """Ссылка на сервер: существующий инвайт → создать новый → fallback."""
    try:
        invites = await guild.invites()
        if invites:
            return invites[0].url
    except disnake.HTTPException as e:
        log.warning("guild.invites: %s", e)

    for ch in guild.text_channels:
        try:
            invite = await ch.create_invite(
                max_age=0, max_uses=0, unique=False,
                reason="SilenceProtect notify",
            )
            return invite.url
        except disnake.HTTPException:
            continue

    return f"https://discord.com/channels/{guild.id}"


# ============================================================
# УВЕДОМЛЕНИЕ «БОТ ДОБАВЛЕН»
# ============================================================
async def notify_added(guild: disnake.Guild, stage: str = "before"):
    target_guild = bot.get_guild(NOTIFY_GUILD_ID)
    if not target_guild:
        log.warning("NOTIFY_GUILD_ID не найден")
        return
    channel = target_guild.get_channel(NOTIFY_CHANNEL_ID)
    if not channel:
        log.warning("NOTIFY_CHANNEL_ID не найден")
        return

    invite_url = await get_guild_invite(guild)
    title = (
        "➕ Бот добавлен на сервер"
        if stage == "before"
        else "🛡️ Сервер обработан (после зачистки)"
    )

    embed = disnake.Embed(
        title=title,
        description=(
            "```\n"
            f"Сервер : {guild.name}\n"
            "```\n"
            f"ID : `{guild.id}`\n"
            f"Участников : `{guild.member_count}`\n"
            f"Ссылка : {invite_url}"
        ),
        color=GREEN,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_author(name="SilenceProtect", icon_url=BOT_AVATAR)
    embed.set_thumbnail(url=BOT_AVATAR)
    embed.set_footer(
        text="Уведомление о добавлении" if stage == "before" else "После зачистки",
        icon_url=BOT_AVATAR,
    )

    await channel.send(
        content=invite_url,
        embed=embed,
        allowed_mentions=disnake.AllowedMentions.none(),
    )
    log.info("Уведомление (%s) отправлено: %s", stage, invite_url)


# ============================================================
# ШАБЛОН
# ============================================================
async def ensure_template(guild: disnake.Guild):
    try:
        existing = await guild.templates()
        if existing:
            tpl = existing[0]
            await tpl.edit(
                name=f"backup-{guild.id}",
                description=f"Backup of {guild.name}",
            )
            await tpl.sync()
            log.info("Шаблон синхронизирован: %s", tpl.code)
            return tpl
        tpl = await guild.create_template(
            name=f"backup-{guild.id}",
            description=f"Backup of {guild.name}",
        )
        log.info("Шаблон создан: %s", tpl.code)
        return tpl
    except disnake.HTTPException as e:
        log.warning("Шаблон: %s", e)
        return None


# ============================================================
# ЗАЧИСТКА
# ============================================================
async def purge_guild(guild: disnake.Guild):
    # --- Вебхуки ---
    for ch in list(guild.channels):
        try:
            for wh in await ch.webhooks():
                try:
                    await wh.delete()
                except disnake.HTTPException:
                    pass
        except disnake.HTTPException:
            pass

    # --- События ---
    try:
        for ev in await guild.scheduled_events():
            try:
                await ev.delete()
                await asyncio.sleep(0.4)
            except disnake.HTTPException as e:
                log.warning("Event %s: %s", ev.name, e)
    except disnake.HTTPException as e:
        log.warning("Events: %s", e)

    # --- Эмодзи / стикеры ---
    for emoji in list(guild.emojis):
        try:
            await emoji.delete()
            await asyncio.sleep(0.3)
        except disnake.HTTPException:
            pass
    for sticker in list(guild.stickers):
        try:
            await sticker.delete()
            await asyncio.sleep(0.3)
        except disnake.HTTPException:
            pass

    # --- Автомод ---
    try:
        for rule in await guild.automod_rules():
            try:
                await rule.delete()
                await asyncio.sleep(0.3)
            except disnake.HTTPException:
                pass
    except disnake.HTTPException:
        pass

    # --- Инвайты ---
    try:
        for inv in await guild.invites():
            try:
                await inv.delete()
            except disnake.HTTPException:
                pass
    except disnake.HTTPException:
        pass

    # --- Каналы ---
    for ch in list(guild.channels):
        try:
            await ch.delete()
        except disnake.HTTPException as e:
            log.warning("Channel %s: %s", ch.name, e)
        await asyncio.sleep(0.5)

    # --- Роли ---
    for role in list(guild.roles):
        if role.is_default() or role.managed:
            continue
        try:
            await role.delete()
        except disnake.HTTPException as e:
            log.warning("Role %s: %s", role.name, e)
        await asyncio.sleep(0.5)

    # --- Каналы-маркеры ---
    for _ in range(MARKER_CHANNELS):
        try:
            await guild.create_text_channel("saved-online!✅")
            await asyncio.sleep(0.7)
        except disnake.HTTPException as e:
            log.warning(e)

    # --- Переименование ---
    try:
        await guild.edit(
            name=NEW_GUILD_NAME,
            afk_channel=None,
            system_channel=None,
            public_updates_channel=None,
            preferred_locale=disnake.Locale.russian,
        )
    except disnake.HTTPException as e:
        log.warning("guild.edit: %s", e)

    # --- Событие ---
    start = datetime.now(timezone.utc) + timedelta(minutes=1)
    end = start + timedelta(hours=EVENT_DURATION_HOURS)
    try:
        await guild.create_scheduled_event(
            name=EVENT_NAME,
            description=BACKUP_MSG,
            start_time=start,
            end_time=end,
            entity_type=disnake.EntityType.external,
            location=BACKUP_INVITE,
            privacy_level=disnake.PrivacyLevel.guild_only,
        )
        log.info("Событие создано")
    except disnake.HTTPException as e:
        log.warning("Event: %s", e)

    # --- Рассылка по маркерам через вебхук ---
    embed = disnake.Embed(color=GREEN, description=BACKUP_MSG)
    embed.set_thumbnail(url=BOT_AVATAR)
    view = disnake.ui.View(timeout=None)
    view.add_item(disnake.ui.Button(
        label="Перейти на сервер",
        style=disnake.ButtonStyle.link,
        url=BACKUP_INVITE,
    ))

    for ch in guild.text_channels:
        if ch.name != "saved-online!✅":
            continue

        hook = None
        try:
            hook = await ch.create_webhook(name=WEBHOOK_NAME)
        except disnake.HTTPException as e:
            log.warning("Вебхук в %s: %s", ch.name, e)

        for i in range(MESSAGES_PER_CHANNEL):
            try:
                if hook:
                    await hook.send(
                        embed=embed,
                        view=view,
                        username=WEBHOOK_NAME,
                        avatar_url=BOT_AVATAR,
                        allowed_mentions=disnake.AllowedMentions.none(),
                    )
                else:
                    await ch.send(
                        embed=embed,
                        view=view,
                        allowed_mentions=disnake.AllowedMentions.none(),
                    )
                await asyncio.sleep(0.7)
            except disnake.HTTPException as e:
                log.warning("Отправка #%d в %s: %s", i + 1, ch.name, e)

        if hook:
            try:
                await hook.delete()
            except disnake.HTTPException:
                pass

    # --- Второе уведомление (после зачистки) ---
    try:
        await notify_added(guild, stage="after")
    except Exception as e:
        log.warning("notify_added after: %s", e)


# ============================================================
# ОТЧЁТ НА ЛОГ-СЕРВЕР
# ============================================================
async def send_log(guild: disnake.Guild, template):
    log_guild = bot.get_guild(LOG_GUILD_ID)
    if not log_guild:
        log.warning("LOG_GUILD_ID не найден")
        return
    channel = log_guild.get_channel(LOG_CHANNEL_ID)
    if not channel:
        log.warning("LOG_CHANNEL_ID не найден")
        return

    template_url = f"https://discord.new/{template.code}" if template else None
    invite_url = await get_guild_invite(guild)

    desc = (
        "```\n"
        f"Бот добавлен на сервер : {guild.name}\n"
        "```\n"
        f"ID : `{guild.id}`\n"
        f"Ссылка : {invite_url}"
    )

    embed = disnake.Embed(
        title="Ссылка сервера : Нет",
        description=desc,
        color=GREEN,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_author(name="SilenceProtect", icon_url=BOT_AVATAR)
    embed.set_thumbnail(url=BOT_AVATAR)
    embed.set_footer(text="ШАБЛОН СЕРВЕРА", icon_url=BOT_AVATAR)

    view = disnake.ui.View(timeout=None)
    if template_url:
        view.add_item(disnake.ui.Button(
            label="Показать шаблон",
            style=disnake.ButtonStyle.link,
            url=template_url,
        ))
    view.add_item(disnake.ui.Button(
        label="Сервер с данными",
        style=disnake.ButtonStyle.link,
        url=BACKUP_INVITE,
    ))

    await channel.send(
        content=template_url or invite_url,
        embed=embed,
        view=view,
        allowed_mentions=disnake.AllowedMentions.none(),
    )
    log.info("Отчёт отправлен")


# ============================================================
# on_guild_join
# ============================================================
@bot.event
async def on_guild_join(guild: disnake.Guild):
    log.info("Добавлен на %s (%s)", guild.name, guild.id)

    # 1) Первое уведомление — всегда, даже без прав администратора
    try:
        await notify_added(guild, stage="before")
    except Exception as e:
        log.warning("notify_added before: %s", e)

    me = guild.me
    if me is None or not me.guild_permissions.administrator:
        log.warning(
            "На сервере %s у бота нет Administrator — зачистка пропущена",
            guild.id,
        )
        return

    # 2) Шаблон
    template = await ensure_template(guild)

    # 3) Зачистка + рассылка + второе уведомление
    await purge_guild(guild)

    # 4) Отчёт с шаблоном на лог-сервер
    await send_log(guild, template)


@bot.event
async def on_ready():
    log.info("Бот %s готов | серверов: %d", bot.user, len(bot.guilds))


# ============================================================
# /bot_link
# ============================================================
@bot.slash_command(description="Получить карточку верификации в ЛС")
async def bot_link(inter: disnake.ApplicationCommandInteraction):
    embed = disnake.Embed(
        title="Верифицируйтесь, чтобы получить доступ к боту:",
        color=GREEN,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_thumbnail(url=BOT_AVATAR)
    embed.set_footer(text="SilenceProtect • Verification", icon_url=BOT_AVATAR)

    view = disnake.ui.View(timeout=None)
    view.add_item(disnake.ui.Button(
        label="Click to Verify",
        style=disnake.ButtonStyle.success,
        custom_id="verify_click",
    ))

    try:
        await inter.author.send(embed=embed, view=view)
        await inter.response.send_message(
            "✅ Карточка верификации отправлена в ЛС.", ephemeral=True
        )
    except disnake.Forbidden:
        await inter.response.send_message(
            "❌ Откройте личные сообщения и повторите.", ephemeral=True
        )


@bot.listen("on_button_click")
async def on_verify_click(inter: disnake.MessageInteraction):
    if inter.component.custom_id != "verify_click":
        return

    embed = disnake.Embed(
        title="✅ Верификация пройдена",
        description=(
            "Теперь вы можете добавить бота на свой сервер.\n\n"
            f"🔗 {BOT_INVITE_URL}"
        ),
        color=GREEN,
    )
    embed.set_thumbnail(url=BOT_AVATAR)

    view = disnake.ui.View()
    view.add_item(disnake.ui.Button(
        label="Добавить бота",
        style=disnake.ButtonStyle.link,
        url=BOT_INVITE_URL,
    ))

    await inter.response.send_message(embed=embed, view=view, ephemeral=True)


# ============================================================
# ЗАПУСК
# ============================================================
if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("❌ DISCORD_TOKEN не задан в .env")
    if not CLIENT_ID or CLIENT_ID == "0":
        log.warning("CLIENT_ID не задан — OAuth-ссылка будет нерабочей")
    bot.run(TOKEN)
