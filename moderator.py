import asyncio
import time
import random
from os import system
from pathlib import Path
from playwright.async_api import async_playwright, Playwright
import re
import tkinter as tk
from tkinter import ttk, messagebox
import threading

# Configuration
USE_WEB = False  # Set to True to use Webster as fallback
MAX_WORDS_PER_LETTER_SET = 50  # Maximum words to fetch from Webster
WORD_TRY_TIMEOUT = 0.1  # Reduced from 0.5 to 0.2 seconds
attempts = 10

#////////////////////////////////////////////////////////////////////took this from an old project, so it has a lot of random stuff. i will improve this. just wait like a day.

# File paths
SCRIPT_DIR = Path(__file__).parent
WORDLISTS_DIR = SCRIPT_DIR / "wordlists"
WORDLISTS_DIR.mkdir(exist_ok=True)

WORKING_WORDS_PATH = WORDLISTS_DIR / "working_words.txt"

BANNED_WORDS = WORDLISTS_DIR / "bannedWords.txt"


#paths
getusedidk = '''
const seenWords = new Set();

// Minimum characters needed to log a word
let MIN_LENGTH = 1;

function clearStoredWords() {
  seenWords.clear();
  console.log("Stored words cleared.");
}

function isValidWord(text) {
  return text
  return /^[A-Z-]+$/.test(text) && text.length >= MIN_LENGTH;
}

const origFillText = CanvasRenderingContext2D.prototype.fillText;
CanvasRenderingContext2D.prototype.fillText = function(text, x, y, maxWidth) {
  if (typeof text === 'string' && isValidWord(text) {//&& !seenWords.has(text)) {
    console.log(text);
    seenWords.add(text);
  }
  return origFillText.apply(this, arguments);
};
'''

LETTER_PATH = "body > div.main.page > div.middle > div.canvasArea > div.round > div"#prompt
PLAYER_PATH = 'copy(document.querySelector("body > div.main.page > div.bottom > div.round > div.otherTurn > span.player").textContent);'
DICTIONARY_GAME_PATH = "body > div.main.page > div.middle > div.canvasArea > div.quickRules > div > span.dictionary"#dictionary
WPP_PATH = "body > div.main.page > div.middle > div.canvasArea > div.quickRules > div > span.wordsPerPrompt"#wpp
JOIN_PATH = "body > div.main.page > div.bottom > div.seating > div.join > button"#join game
GAMEFULL_PATH = "body > div.main.page > div.bottom > div.seating > div.join > span"#game full
AUTOJOIN_PATH = "body > div.main.page > div.bottom > div.round > button"#auto join
TURN_PATH = "body > div.main.page > div.bottom > div.round > div.otherTurn > span.player"# player turn
MYTURN_PATH = "body > div.main.page > div.bottom > div.round > div.selfTurn"# your turn if not hidden i think.
INPUT_PATH = "body > div.main.page > div.bottom > div.round > div.selfTurn > form > input"#input field
STATS_PATH = "body > div.pages > div.main.page > div.sidebar > div.statsTableContainer.darkScrollbar > table > tbody"#stats table, inside tr id="" nickname, other.
PLAYERS_PATH = "body > div.pages > div.main.page > div.sidebar > div.room.pane > div.people > div.content > div.list.darkScrollbar"#list of players in room
CHAT_INPUT_PATH = "body > div.pages > div.main.page > div.sidebar > div.chat.pane > div.input > textarea"#chat input
CHAT_FILTER_PATH = "body > div.pages > div.main.page > div.sidebar > div.chat.pane > div.log.darkScrollbar > button"#chat filter
CHAT_PATH = "body > div.pages > div.main.page > div.sidebar > div.chat.pane > div.log.darkScrollbar"
SCHAT_PATH = "body > div.pages > div.main.page > div.sidebar > div.chat.pane > div.log.darkScrollbar > div:nth-child(145)"#system chat. the bigger the number, the newer. contains time and text in spans.  
PCHAT_PATH = "body > div.pages > div.main.page > div.sidebar > div.chat.pane > div.log.darkScrollbar > div:nth-child(151)"#player chat. contains time, text, badges, author guest.
NAME2_PATH = "body > div.pages > div.main.page > div.sidebar > div.chat.pane > div.log.darkScrollbar > div:nth-child(151) > a > img"#guest name
NAME_PATH = "body > div.pages > div.main.page > div.sidebar > div.chat.pane > div.log.darkScrollbar > div:nth-child(158) > a"#author twitch
NAME4_PATH = "body > div.pages > div.main.page > div.sidebar > div.chat.pane > div.log.darkScrollbar > div:nth-child(158) > a > img:nth-child(2)"#name
WORDSUSEDAMOUNT_PATH = "body > div.top > div.info > span.gameStats > span.words"#words used amount
STARTINGIN_PATH = "body > div.main.page > div.top > div > header"

NAME_INPUT_PATH = "body > div.pages > div.setNickname.page > form > div.line > input"
JOINTHINGY_PATH = "body > div.pages > div.setNickname.page > form > div.line > button"

#host
BOMBPARTY_DIV_PATH = "body > div > div.home.page > div.columns.section > div.left > div > form > div.gameSelection.lightScrollbar > div:nth-child(2)" #click this
MAKE_PRIVATE_PATH = "body > div > div.home.page > div.columns.section > div.left > div > form > div.line > label:nth-child(5)" #click dis too
HOSTBUTTON_PATH = "body > div > div.home.page > div.columns.section > div.left > div > form > div.line > button" #make room
STARTGAME_PATH = "body > div.main.page > div.top > div > div > a"
ROUND_IN_PROGRESS_PATH = "body > div.main.page > div.top > div > header" #Waiting for.. Round will start in... 0s! means game is ongoing.

somenamechanger = "body > div.pages > div.setNickname.page > form > div.line > input"
peopleamount = "body > div.top > div.info.privateRoom > span.room > span.playerCount"
roomname = "body > div.top > div.info.privateRoom > span.room > span.roomName"
containstitlepartyleaderme = "body > div.top > div.mainBadge"
JOINED_PATH = "body > div.main.page > div.bottom > div.seating > div.joined" #hidden if not joined

seating = "body > div.main.page > div.bottom > div.seating" #hidden in game.
round = "body > div.main.page > div.bottom > div.round > button" #visible in game, hidden when not.

js = "bombPulseTimer"

finder_url = "https://www.merriam-webster.com/wordfinder/classic/contains/all/-1/q/1"

MAX_PLAYERS = 30
ttimeout = 50000*2
site = "jklm.fun"
NAME = "anti nazi"

def title(name):
    system(f"title {name}")

# Global word collections
all_words = set()  # All valid words found
banned = set()  # Banned words
bots = list() #dict


ban_list = set()

# =========================
# SETTINGS / GLOBALS
# =========================

running = False
tasks = []
loop = None
browser = None

# banned words
banned = ["badword1", "badword2"]

# active bots
active_bots = {}

# ==========================================
# BOT CLASS
# ==========================================

class BotData:
    def __init__(self, task, room, name):
        self.task = task
        self.room = room
        self.name = name





#todo /////////////////////////////////////////    Add words used by players to new words list to use in future. check if word in it first and make efficient.    /////////////////////////////////////////



def add_to_wordlist(word):
    word_upper = word.upper()
    if word_upper not in banned:
        banned.add(word_upper)
        
        return True




    
async def get_player_turn(frame):
    try:
        return await frame.locator(TURN_PATH, timeout=700)
    except Exception:
        raise ProcessLookupError


async def async_type_word(frame, word):
    """Type a word quickly"""
    try:
        button = frame.locator(INPUT_PATH)
        await button.click(timeout = ttimeout)
        await button.fill("")  # Clear first
        await frame.type(INPUT_PATH, word, delay=1)  # Reduced delay
        #time.sleep(0)
        await frame.press(INPUT_PATH, "Enter")
        return word
    except Exception as e:
        print(f"Error typing word: {e}")
        return None
    

async def is_round_on(frame):
    return "in 0s" in await frame.locator(ROUND_IN_PROGRESS_PATH).inner_text()





async def mainloop(frame, isleader=False):
    while True:
        try:
            # Check if round is ongoing
            round_on = await is_round_on(frame)

            if isleader:
                # If round not on, wait for all bots to join
                if not round_on:
                    try:
                        await asyncio.sleep(5)
                        await frame.page.locator(STARTGAME_PATH).click()
                    except Exception:
                        print("failed insta starting.")
                    continue

            # Wait a tiny bit if not leader
            if not isleader:
                await asyncio.sleep(0.05)
                continue


            await asyncio.sleep(0.02)

        except Exception as e:
            print(f"Error in mainloop: {e}")
            await asyncio.sleep(0.1)




async def looper(frame):
    processed_messages = set()
    banned_users = set()

    CHAT_ROWS = (
        "body > div.pages > div.main.page > div.sidebar > div.chat.pane "
        "> div.log.darkScrollbar > div"
    )

    PLAYER_ROWS = (
        "body > div.pages > div.main.page > div.sidebar > div.room.pane "
        "> div.people > div.content > div.list.darkScrollbar > div"
    )

    while True:
        try:
            await frame.page.mouse.click(500, 500)

            # Get recent chat rows
            chat_rows = await frame.page.locator(CHAT_ROWS).all()
            recent_rows = chat_rows[-10:]

            for row in recent_rows:
                try:
                    # Username from chat
                    author_locator = row.locator("a.author")
                    username = (await author_locator.inner_text()).strip()
                    author_locator = row.locator("a.author")
                    guest_id = await author_locator.get_attribute("data-tooltip-text")
                    #guest_id = guest_id.strip() if guest_id else username

                    # Message text
                    text_locator = row.locator("span.text")
                    message = (await text_locator.inner_text()).strip()

                    unique_id = f"{username}:{message}"

                    if unique_id in processed_messages:
                        continue

                    processed_messages.add(unique_id)

                    print(f"{username}: {message}")

                    upper_message = message.upper()

                    for word in banned:
                        if word.upper() in upper_message:

                            if username in banned_users:
                                break

                            banned_users.add(username)

                            print(f"[BAN FLAGGED] {username} -> {word}")

                            try:
                                # =========================
                                # FIND PLAYER IN PLAYER LIST
                                # =========================

                                player_rows = await frame.page.locator(PLAYER_ROWS).all()

                                for player in player_rows:
                                    try:
                                        auth = await player.locator(
                                            "div.main > div.auth"
                                        ).inner_text()

                                        auth = auth.strip()

                                        # Match Guest (0), Guest (1), etc
                                        if auth == guest_id:

                                            print(f"Found player row for {username}, {guest_id}")

                                            # Open profile
                                            await player.click()

                                            await asyncio.sleep(0.3)

                                            # Click ban button
                                            ban_button = frame.page.locator(
                                                "body > div.pages > div.main.page "
                                                "> div.sidebar > div.userProfile.pane "
                                                "> div.content > div.manage "
                                                "> button.styled.toggleBan"
                                            )

                                            await ban_button.click()

                                            print(f"[BANNED] {username}, {guest_id} -> {word}")

                                            break

                                    except Exception as e:
                                        print(f"Player search error: {e}")

                            except Exception as e:
                                print(f"Ban process failed: {e}")

                            break

                except Exception as e:
                    print(f"Error reading message row: {e}")

        except Exception as e:
            print(f"Error in chat monitoring: {e}")

        await asyncio.sleep(0.1)


async def looper(frame):
    processed_messages = set()
    banned_users = set()

    CHAT_ROWS = (
        "body > div.pages > div.main.page > div.sidebar "
        "> div.chat.pane > div.log.darkScrollbar > div"
    )

    PLAYER_ROWS = (
        "body > div.pages > div.main.page > div.sidebar "
        "> div.room.pane > div.people > div.content "
        "> div.list.darkScrollbar > div"
    )

    ROOM_TAB = (
        "body > div.pages > div.main.page > div.sidebar "
        "> div.tabs > a.room"
    )

    BAN_BUTTON = (
        "body > div.pages > div.main.page > div.sidebar "
        "> div.userProfile.pane > div.content "
        "> div.manage > button.styled.toggleBan"
    )

    while True:
        try:
            # Prevent AFK
            await frame.page.mouse.click(500, 500)

            # Get chat rows
            chat_rows = await frame.page.locator(CHAT_ROWS).all()

            # Only newest messages
            recent_rows = chat_rows[-10:]

            for row in recent_rows:
                try:
                    # =========================
                    # AUTHOR
                    # =========================

                    author_locator = row.locator("a.author")

                    if await author_locator.count() == 0:
                        continue

                    username = (
                        await author_locator.inner_text()
                    ).strip()

                    guest_id = await author_locator.get_attribute(
                        "data-tooltip-text"
                    )

                    if not guest_id:
                        continue

                    guest_id = guest_id.strip()

                    # =========================
                    # MESSAGE
                    # =========================

                    text_locator = row.locator("span.text")

                    if await text_locator.count() == 0:
                        continue

                    message = (
                        await text_locator.inner_text()
                    ).strip()

                    if not message:
                        continue

                    # Prevent duplicate processing
                    unique_id = f"{guest_id}:{message}"

                    if unique_id in processed_messages:
                        continue

                    processed_messages.add(unique_id)

                    print(f"[CHAT] {username} ({guest_id}): {message}")

                    # Prevent memory growth
                    if len(processed_messages) > 5000:
                        processed_messages.clear()

                    upper_message = message.upper()

                    # =========================
                    # CHECK BANNED WORDS
                    # =========================

                    should_ban = False

                    for word in banned:
                        if word.upper() in upper_message:
                            should_ban = True
                            matched_word = word
                            break

                    if not should_ban:
                        continue

                    # Already banned
                    if guest_id in banned_users:
                        continue

                    banned_users.add(guest_id)

                    print(f"[BAN FLAGGED] {username} ({guest_id}) -> {matched_word}")

                    try:
                        # =========================
                        # REFRESH PLAYER LIST
                        # =========================

                        room_tab = frame.page.locator(ROOM_TAB)

                        if await room_tab.count() > 0:
                            await room_tab.click()
                            await asyncio.sleep(0.5)

                        # =========================
                        # FIND PLAYER
                        # =========================

                        player_rows = await frame.page.locator(
                            PLAYER_ROWS
                        ).all()

                        found_player = False

                        for player in player_rows:
                            try:
                                auth_locator = player.locator(
                                    "div.main > div.auth"
                                )

                                if await auth_locator.count() == 0:
                                    continue

                                auth = (
                                    await auth_locator.inner_text()
                                ).strip()

                                # Match Guest (0)
                                if auth != guest_id:
                                    continue

                                found_player = True

                                print(f"[FOUND PLAYER] {guest_id}")

                                # Open profile
                                await player.click()

                                await asyncio.sleep(0.5)

                                # =========================
                                # CLICK BAN BUTTON
                                # =========================

                                ban_button = frame.page.locator(BAN_BUTTON)

                                if await ban_button.count() == 0:
                                    print(f"[ERROR] Ban button not found for {guest_id}")
                                    break

                                await ban_button.click()

                                print(f"[BANNED] {username} ({guest_id})")

                                await asyncio.sleep(0.5)

                                break

                            except Exception as e:
                                print(f"Player row error: {e}")

                        if not found_player:
                            print(f"[ERROR] Could not find player {guest_id}")

                    except Exception as e:
                        print(f"Ban process failed: {e}")

                except Exception as e:
                    print(f"Message processing error: {e}")

        except Exception as e:
            print(f"Main loop error: {e}")

        await asyncio.sleep(0.1)



#async def bot_instance(browser, name, url, instance_id):
async def bot_instance(roomcode, bot_name):

    bot_id = f"{bot_name} ({roomcode})"

    context = None
    try:
        context = await browser.new_context()
        page = await context.new_page()


        await page.goto(f"https://jklm.fun/{roomcode}", wait_until="domcontentloaded")
        await page.click(NAME_INPUT_PATH)
        await page.fill(NAME_INPUT_PATH, bot_name)
        await page.click(JOINTHINGY_PATH)

        await asyncio.sleep(1)
        await page.mouse.click(500, 500)

        target_frame = None

        # Wait up to 30 seconds for the game iframe to load
        for _ in range(300):  # 300 * 0.1 = 30 seconds
            try:
                for frame in page.frames:
                    try:
                        element = await frame.query_selector(JOIN_PATH)
                        if element:
                            target_frame = frame
                            break
                    except Exception:
                        continue

                if target_frame:
                    break

            except Exception as e:
                print(f"Frame search error: {e}")

            await asyncio.sleep(0.1)

        if not target_frame:
            print(f"Bot {bot_name}: Could not find game frame after 30 seconds")
            return


        # ✅ IDLE LOOP - stays alive, auto-rejoins if needed
        await looper(target_frame)


    except asyncio.CancelledError:
        pass

    except Exception as e:
        print(f"{bot_name} crashed: {e}")

    finally:
        try:
            await page.close()
            if context:
                await context.close()
        except:
            pass

        if bot_id in active_bots:
            del active_bots[bot_id]

        root.after(0, refresh_bot_list)




'''
async def setup():
    async with async_playwright() as p:
        # Launch browser with optimizations
        browser = await p.chromium.launch(
            headless=False,
            args=[
                "--mute-audio",
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-sandbox"
            ]
        )
        
        print("--jklm botter--")
        title("jklm botter")
        
        def parse_input(inp):
            parts = inp.strip().split()
            if not parts:
                return None, None, None

            mode = parts[0]
            
            if len(parts) < 2:
                print("Room code required.")
                return None, None, None

            roomcode = parts[1]
            args = {}
            
            for part in parts[2:]:
                if part.startswith("-"):
                    if "=" in part:
                        key, value = part[1:].split("=", 1)
                        if value.isdigit():
                            value = int(value)
                        elif "," in value:
                            value = value.split(",")
                        args[key] = value
                    else:
                        args[part[1:]] = True
                else:
                    print(f"Ignoring invalid argument: {part}")

            return mode, roomcode, args
        
        while True:
            print(f"\nStats: {len(banned)} words loaded")
            print("\nModes:")
            print("1. quickbot - args: [-roomcode, -name, -amount]")
            print("2. bot - args: [-roomcode, -name, -amount]")
            print("q. quit")

            inp = input("\nEnter mode: ").strip()
            
            if inp.lower() == 'q':
                break
                
            mode, roomcode, args = parse_input(inp)

            if mode not in {"1", "2", "3"}:
                print("Enter a valid mode (1, 2 or q).")
                continue
            
            try:
                amount = int(args.get("amount", 1))
                if amount <= 0:
                    raise ValueError("amount must be positive.")
                if amount > 8:
                    raise ValueError("amount cannot be greater than 8.")

                base_name = args.get("name", "Bot")
                tasks = []
                
                for i in range(amount):
                    bot_name = base_name if i == 0 else f"{base_name}{i}"
                    print(f"Starting bot: {bot_name}")
                    task = asyncio.create_task(bot_instance(browser, roomcode, bot_name, i))
                    
                    tasks.append(task)
                    await asyncio.sleep(0.2)  # Reduced delay
                
                # Wait for all bots
                try:
                    await asyncio.gather(*tasks)
                except KeyboardInterrupt:
                    print("\nShutting down bots...")
                    for task in tasks:
                        task.cancel()
                    await asyncio.sleep(0.5)
                    
            except Exception as e:
                print(f"Error: {e}")
                continue

        await browser.close()
    
    #save_wordlists()


async def main():
    await setup()


if __name__ == "__main__":
    asyncio.run(main())
'''


#cpt. /////////////////////////////////////////////////////////////////////////////


# ==========================================
# PLAYWRIGHT
# ==========================================

async def start_browser():
    global browser

    p = await async_playwright().start()

    browser = await p.chromium.launch(
        headless=False,
        args=[
            "--mute-audio",
            "--disable-blink-features=AutomationControlled",
            "--disable-dev-shm-usage",
            "--no-sandbox"
        ]
    )



# ==========================================
# TKINTER
# ==========================================

root = tk.Tk()
root.title("JKLM Botter")
root.geometry("850x550")

# ==========================================
# VARIABLES
# ==========================================

roomcode_var = tk.StringVar()
name_var = tk.StringVar(value="Bot")
amount_var = tk.StringVar(value="1")

# ==========================================
# FUNCTIONS
# ==========================================

def refresh_bot_list():

    bot_listbox.delete(0, tk.END)

    for bot_id in active_bots:
        bot_listbox.insert(tk.END, bot_id)

    stats_label.config(
        text=f"Active Bots: {len(active_bots)} | Banned Words: {len(banned)}"
    )


def add_bots():
    global browser

    # browser not ready yet
    if browser is None:
        messagebox.showerror(
            "Browser Not Ready",
            "The browser is still starting. Please wait a second."
        )
        return

    roomcode = roomcode_var.get().strip().upper()
    base_name = name_var.get().strip()

    # validate room code
    if len(roomcode) != 4 or not roomcode.isalpha():
        messagebox.showerror(
            "Invalid Room",
            "Room codes are 4 letters."
        )
        return

    # prevent duplicate room groups
    for bot_id, bot in active_bots.items():

        if bot.room.upper() == roomcode:

            messagebox.showwarning(
                "Room Already Active",
                "You cannot have two bot groups in the same room."
            )

            return

    # validate amount
    try:
        amount = int(amount_var.get())

    except:
        messagebox.showerror(
            "Invalid Amount",
            "Amount must be a number."
        )
        return

    if amount < 1:
        messagebox.showerror(
            "Invalid Amount",
            "Amount must be at least 1."
        )
        return

    if amount > 15:
        messagebox.showerror(
            "Invalid Amount",
            "Maximum bot amount is 15."
        )
        return

    created = []

    try:

        for i in range(amount):

            bot_name = base_name if i == 0 else f"{base_name}{i}"

            bot_id = f"{bot_name} ({roomcode})"

            # create task
            future = asyncio.run_coroutine_threadsafe(
                bot_instance(roomcode, bot_name),
                loop
            )

            # save instantly so duplicates cannot happen
            active_bots[bot_id] = BotData(
                future,
                roomcode,
                bot_name
            )

            created.append(bot_id)

        refresh_bot_list()

    except Exception as e:

        # rollback if something failed
        for bot_id in created:

            if bot_id in active_bots:

                try:
                    active_bots[bot_id].task.cancel()
                except:
                    pass

                del active_bots[bot_id]

        refresh_bot_list()

        messagebox.showerror(
            "Failed To Start Bots",
            str(e)
        )


def kill_selected_bot():

    selected = bot_listbox.curselection()

    if not selected:
        return

    bot_id = bot_listbox.get(selected[0])

    bot = active_bots.get(bot_id)

    if not bot:
        return

    bot.task.cancel()

    if bot_id in active_bots:
        del active_bots[bot_id]

    refresh_bot_list()


def kill_all_bots():

    for bot_id in list(active_bots.keys()):

        bot = active_bots[bot_id]

        bot.task.cancel()

    active_bots.clear()

    refresh_bot_list()


# ==========================================
# BANNED WORDS EDITOR
# ==========================================

def open_banned_words_editor():

    editor = tk.Toplevel(root)

    editor.title("Banned Words")
    editor.geometry("500x450")

    editor.transient(root)

    # listbox frame
    list_frame = ttk.Frame(editor)
    list_frame.pack(fill="both", expand=True, padx=10, pady=10)

    words_list = tk.Listbox(list_frame)
    words_list.pack(side="left", fill="both", expand=True)

    scrollbar = ttk.Scrollbar(
        list_frame,
        orient="vertical",
        command=words_list.yview
    )

    scrollbar.pack(side="right", fill="y")

    words_list.config(yscrollcommand=scrollbar.set)

    # load words
    for word in banned:
        words_list.insert(tk.END, word)

    # input frame
    input_frame = ttk.Frame(editor)
    input_frame.pack(fill="x", padx=10)

    new_word_var = tk.StringVar()

    word_entry = ttk.Entry(
        input_frame,
        textvariable=new_word_var
    )

    word_entry.pack(side="left", fill="x", expand=True)

    def add_word():

        word = new_word_var.get().strip()

        if not word:
            return

        words_list.insert(tk.END, word)

        new_word_var.set("")

    def remove_selected():

        selected = words_list.curselection()

        if not selected:
            return

        words_list.delete(selected[0])

    ttk.Button(
        input_frame,
        text="Add",
        command=add_word
    ).pack(side="left", padx=5)

    ttk.Button(
        input_frame,
        text="Remove",
        command=remove_selected
    ).pack(side="left")

    # save button
    def save_words():

        global banned

        banned = list(
            words_list.get(0, tk.END)
        )

        stats_label.config(
            text=f"Active Bots: {len(active_bots)} | Banned Words: {len(banned)}"
        )

        messagebox.showinfo(
            "Saved",
            "Banned words saved successfully."
        )

    ttk.Button(
        editor,
        text="Save",
        command=save_words
    ).pack(pady=10)


# ==========================================
# ASYNC LOOP
# ==========================================

def async_thread():

    global loop

    loop = asyncio.new_event_loop()

    asyncio.set_event_loop(loop)

    loop.run_until_complete(start_browser())

    loop.run_forever()


threading.Thread(
    target=async_thread,
    daemon=True
).start()

# ==========================================
# UI
# ==========================================

main = ttk.Frame(root, padding=10)
main.pack(fill="both", expand=True)

# room
ttk.Label(main, text="Room Code").pack(anchor="w")

ttk.Entry(
    main,
    textvariable=roomcode_var
).pack(fill="x", pady=5)

# name
ttk.Label(main, text="Bot Name").pack(anchor="w")

ttk.Entry(
    main,
    textvariable=name_var
).pack(fill="x", pady=5)

# amount
ttk.Label(main, text="Amount").pack(anchor="w")

ttk.Entry(
    main,
    textvariable=amount_var
).pack(fill="x", pady=5)

# buttons
button_frame = ttk.Frame(main)
button_frame.pack(fill="x", pady=10)

ttk.Button(
    button_frame,
    text="Add Bots",
    command=add_bots
).pack(side="left", padx=5)

ttk.Button(
    button_frame,
    text="Kill Selected",
    command=kill_selected_bot
).pack(side="left", padx=5)

ttk.Button(
    button_frame,
    text="Kill All",
    command=kill_all_bots
).pack(side="left", padx=5)

ttk.Button(
    button_frame,
    text="Edit Banned Words",
    command=open_banned_words_editor
).pack(side="left", padx=5)

# bot list
ttk.Label(main, text="Running Bots").pack(anchor="w")

bot_listbox = tk.Listbox(main, height=18)
bot_listbox.pack(fill="both", expand=True, pady=5)

# stats
stats_label = ttk.Label(
    main,
    text="Active Bots: 0 | Banned Words: 0"
)

stats_label.pack(anchor="w")

# ==========================================
# CLOSE
# ==========================================

def on_close():

    kill_all_bots()

    try:
        loop.stop()
    except:
        pass

    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_close)

refresh_bot_list()

root.mainloop()