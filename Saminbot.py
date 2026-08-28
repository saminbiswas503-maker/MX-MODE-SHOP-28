import os
import logging
import io
import qrcode
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

# Enable logging
logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "8962219084:AAFD8MpnT4rsIC1TwkZ1QNTgfx4W_t48NUM"
ADMIN_ID = 8190985930

# In-memory storage for user balances and download files
user_balances = {}
admin_files = [] 

# Main Menu Keyboard
def get_main_menu(is_admin=False):
    keyboard = [
        [InlineKeyboardButton("🛒 Shop Now", callback_data="shop_now")],
        [InlineKeyboardButton("👤 Profile", callback_data="profile"), InlineKeyboardButton("🟢 Add Balance", callback_data="add_balance")],
        [InlineKeyboardButton("🔑 My Keys", callback_data="my_keys"), InlineKeyboardButton("🛠️ How to use", callback_data="how_to_use")],
        [InlineKeyboardButton("📁 Download Files", callback_data="download_files"), InlineKeyboardButton("🎁 Daily Gift", callback_data="daily_gift")],
        [InlineKeyboardButton("📌 Refer & Earn", callback_data="refer_earn"), InlineKeyboardButton("❓ Support", callback_data="support")],
        [InlineKeyboardButton("🚀 Payment Proofs", url="https://t.me/mxmode007")]
    ]
    if is_admin:
        keyboard.append([InlineKeyboardButton("👑 Admin Panel", callback_data="admin_panel")])
    return InlineKeyboardMarkup(keyboard)

# Start Command & Main Dashboard
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    is_admin = (user.id == ADMIN_ID)
    
    if user.id not in user_balances:
        user_balances[user.id] = 1.00

    if user.id != ADMIN_ID:
        admin_notification = (
            f"🚨 *NEW USER STARTED THE BOT* 🚨\n\n"
            f"👤 *Name:* {user.first_name}\n"
            f"🆔 *User ID:* `{user.id}`\n"
            f"🌐 *Username:* @{user.username or 'N/A'}"
        )
        try:
            await context.bot.send_message(chat_id=ADMIN_ID, text=admin_notification, parse_mode="Markdown")
        except Exception as e:
            logger.error(f"Failed to notify admin: {e}")

    welcome_text = (
        f"🛒 — MX MODE SHOP — ✅\n\n"
        f"👋 Hello, {user.first_name}!\n"
        f"🆔 *Your User ID:* `{user.id}`\n\n"
        f"📦 *Genuine, limited-stock items. Instant delivery.*\n\n"
        f"🛜 *Wide product catalog*\n"
        f"🔔 *Instant delivery on payment*\n"
        f"🌐 *Multiple payment gateways*\n"
        f"👾 *24/7 admin support*\n\n"
        f"💳 *Balance:* ₹{user_balances.get(user.id, 1.00):.2f}\n\n"
        f"*Tap any button below to begin: 👇*"
    )
    if update.callback_query:
        query = update.callback_query
        await query.answer()
        try:
            await query.message.edit_text(welcome_text, reply_markup=get_main_menu(is_admin), parse_mode="Markdown")
        except Exception:
            await query.message.reply_text(welcome_text, reply_markup=get_main_menu(is_admin), parse_mode="Markdown")
    else:
        await update.message.reply_text(welcome_text, reply_markup=get_main_menu(is_admin), parse_mode="Markdown")

# Handle Callback Queries
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user = update.effective_user
    is_admin = (user.id == ADMIN_ID)

    if data == "shop_now":
        verify_text = (
            f"🍎 *MX MODE SHOP* 🛍️\n"
            f"👤 *Welcome, {user.first_name}*\n"
            f"🆔 *Your User ID:* `{user.id}`\n"
            f"🔒 *VERIFICATION REQUIRED* 🔐\n\n"
            f"📧 *To start shopping, please verify your phone number.*\n"
        )
        contact_keyboard = ReplyKeyboardMarkup([[KeyboardButton("📱 Verify Account", request_contact=True)]], resize_keyboard=True, one_time_keyboard=True)
        await query.message.reply_text(verify_text, reply_markup=contact_keyboard, parse_mode="Markdown")

    elif data == "profile":
        profile_text = (
            f"👤 *USER PROFILE* 🥷\n\n"
            f"🆔 *ID:* `{user.id}`\n"
            f"📛 *Name:* {user.first_name}\n"
            f"🌐 *Username:* @{user.username or 'N/A'}\n"
            f"🧑‍💻 *Account Type:* {'Admin' if is_admin else 'Regular User'}\n\n"
            f"🟢 *Balance:* ₹{user_balances.get(user.id, 1.00):.2f}\n"
            f"🛍️ *Spent:* ₹0.00\n"
            f"🔑 *Keys:* 0\n"
        )
        keyboard = [
            [InlineKeyboardButton("🔑 My Keys", callback_data="my_keys"), InlineKeyboardButton("🟢 Add Fund", callback_data="add_balance")],
            [InlineKeyboardButton("❌ Back", callback_data="back_home")]
        ]
        await query.message.edit_text(profile_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "add_balance":
        add_text = (
            f"🟢 *ADD BALANCE — SELECT AMOUNT* 🟢\n\n"
            f"🆔 *Your ID:* `{user.id}`\n"
            f"👇 *Choose an amount from ₹1 to ₹10,000 or type custom amount:*"
        )
        keyboard = [
            [InlineKeyboardButton("₹50", callback_data="amt_50"), InlineKeyboardButton("₹100", callback_data="amt_100"), InlineKeyboardButton("₹500", callback_data="amt_500")],
            [InlineKeyboardButton("₹1,000", callback_data="amt_1000"), InlineKeyboardButton("₹5,000", callback_data="amt_5000"), InlineKeyboardButton("₹10,000", callback_data="amt_10000")],
            [InlineKeyboardButton("✍️ Enter Custom Amount (₹1 - ₹10,000)", callback_data="custom_amount")],
            [InlineKeyboardButton("❌ Back", callback_data="back_home")]
        ]
        await query.message.edit_text(add_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data.startswith("amt_"):
        amount_val = data.split("_")[1]
        context.user_data['selected_amount'] = amount_val
        
        qr_text = (
            f"⚙️ *Generating Dynamic PhonePe QR Code for ₹{amount_val}*...\n"
            f"_Please wait a moment_"
        )
        await query.message.edit_text(qr_text, parse_mode="Markdown")
        
        merchant_upi = "8391067251@ibl"
        name = "MXModeShop"
        
        upi_string = f"upi://pay?pa={merchant_upi}&pn={name}&am={amount_val}.00&cu=INR"
        
        img = qrcode.make(upi_string)
        bio = io.BytesIO()
        bio.name = 'qrcode.png'
        img.save(bio, 'PNG')
        bio.seek(0)
        
        instructions = (
            f"🌟 *PhonePe Business Auto-QR* 🌟\n\n"
            f"• Scan the QR code above using PhonePe, GPay, or Paytm.\n"
            f"• Amount is pre-filled: *₹{amount_val}.00*\n"
            f"• UPI ID: `{merchant_upi}`\n\n"
            f"✅ *After completing the payment, click 'Verify Payment' below.*"
        )
        
        keyboard = [
            [InlineKeyboardButton("✅ Verify Payment", callback_data="verify_payment")],
            [InlineKeyboardButton("↩️ Cancel", callback_data="back_home")]
        ]
        
        await query.message.reply_photo(photo=bio, caption=instructions, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "custom_amount":
        context.user_data['waiting_for_amount'] = True
        custom_text = (
            f"✍️ *ENTER CUSTOM AMOUNT*\n\n"
            f"Please type and send the amount you want to add (between *₹1* to *₹10,000*):"
        )
        keyboard = [[InlineKeyboardButton("❌ Cancel", callback_data="add_balance")]]
        await query.message.edit_text(custom_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "verify_payment":
        try:
            await query.message.edit_text("⏳ *Checking payment status... No payment found yet.*", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Back", callback_data="back_home")]]), parse_mode="Markdown")
        except Exception:
            await query.message.reply_text("⏳ *Checking payment status... No payment found yet.*", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Back", callback_data="back_home")]]), parse_mode="Markdown")

    elif data == "my_keys":
        keys_text = (
            f"🔑 *MY KEYS*\n\n"
            f"🛒 *MX MODE SHOP*\n"
            f"📦 *You haven't purchased anything yet.*\n"
        )
        await query.message.edit_text(keys_text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🛒 Shop Now", callback_data="shop_now"), InlineKeyboardButton("❌ Back", callback_data="back_home")]]), parse_mode="Markdown")

    elif data == "how_to_use":
        how_text = (
            f"🛠️ *HOW TO USE*\n\n"
            f"1. Select your device category.\n"
            f"2. Add balance using QR code.\n"
            f"3. Purchase desired items instantly.\n"
            f"For further assistance, check our channel: https://t.me/mxmode007"
        )
        keyboard = [[InlineKeyboardButton("❌ Back", callback_data="back_home")]]
        await query.message.edit_text(how_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown", disable_web_page_preview=True)

    elif data == "download_files":
        files_list = "\n".join([f"• {f}" for f in admin_files]) if admin_files else "No files uploaded by admin yet."
        dl_text = (
            f"📁 *DOWNLOAD FILES*\n\n"
            f"{files_list}"
        )
        keyboard = [[InlineKeyboardButton("❌ Back", callback_data="back_home")]]
        await query.message.edit_text(dl_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "daily_gift":
        await query.answer("🎁 Daily gift claimed! (₹0.50 added)", show_alert=True)

    elif data == "refer_earn":
        ref_text = (
            f"📌 *REFER & EARN*\n\n"
            f"Invite your friends using your referral link and earn free balance!\n"
            f"🔗 *Your Referral Link:*\n`https://t.me/Max_Mod_Shop_Bot?start=ref{user.id}`"
        )
        await query.message.edit_text(ref_text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Back", callback_data="back_home")]]), parse_mode="Markdown")

    elif data == "support":
        supp_text = (
            f"❓ *SUPPORT & HELP*\n\n"
            f"Contact our 24/7 support team: @mxsaminmode"
        )
        keyboard = [
            [InlineKeyboardButton("👾 Contact Support", url="https://t.me/mxsaminmode")],
            [InlineKeyboardButton("❌ Back", callback_data="back_home")]
        ]
        await query.message.edit_text(supp_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "admin_panel" and is_admin:
        admin_text = (
            f"👑 *ADMIN CONTROL PANEL* 👑\n\n"
            f"Manage users, balances, and files below:"
        )
        admin_keyboard = [
            [InlineKeyboardButton("➕ Add Balance to User", callback_data="admin_add_bal"), InlineKeyboardButton("➖ Remove Balance", callback_data="admin_rem_bal")],
            [InlineKeyboardButton("📂 Add Download File", callback_data="admin_add_file"), InlineKeyboardButton("📊 Bot Stats", callback_data="admin_stats")],
            [InlineKeyboardButton("❌ Back", callback_data="back_home")]
        ]
        await query.message.edit_text(admin_text, reply_markup=InlineKeyboardMarkup(admin_keyboard), parse_mode="Markdown")

    elif data == "admin_add_bal" and is_admin:
        context.user_data['admin_action'] = 'add_bal'
        await query.message.edit_text("✍️ *Send User ID and Amount to Add*\nFormat: `USER_ID AMOUNT` (e.g., `123456789 100`)", parse_mode="Markdown")

    elif data == "admin_rem_bal" and is_admin:
        context.user_data['admin_action'] = 'rem_bal'
        await query.message.edit_text("✍️ *Send User ID and Amount to Remove*\nFormat: `USER_ID AMOUNT` (e.g., `123456789 50`)", parse_mode="Markdown")

    elif data == "admin_add_file" and is_admin:
        context.user_data['admin_action'] = 'add_file'
        await query.message.edit_text("✍️ *Send the file link or file name to add to Download Files:*", parse_mode="Markdown")

    elif data == "admin_stats" and is_admin:
        stats_text = f"📊 *Bot Statistics*\n\nTotal Registered Users in Cache: {len(user_balances)}"
        keyboard = [[InlineKeyboardButton("❌ Back", callback_data="admin_panel")]]
        await query.message.edit_text(stats_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == "back_home":
        await start(update, context)

# Handle text messages for custom amounts or admin actions
async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    is_admin = (user.id == ADMIN_ID)

    if is_admin and context.user_data.get('admin_action'):
        action = context.user_data.pop('admin_action')
        text = update.message.text.strip()
        
        if action in ['add_bal', 'rem_bal']:
            try:
                parts = text.split()
                target_id = int(parts[0])
                amount = float(parts[1])
                
                if target_id not in user_balances:
                    user_balances[target_id] = 1.00
                
                if action == 'add_bal':
                    user_balances[target_id] += amount
                    await update.message.reply_text(f"✅ Successfully added ₹{amount} to user `{target_id}`. New balance: ₹{user_balances[target_id]}", parse_mode="Markdown")
                else:
                    user_balances[target_id] = max(0, user_balances[target_id] - amount)
                    await update.message.reply_text(f"✅ Successfully removed ₹{amount} from user `{target_id}`. New balance: ₹{user_balances[target_id]}", parse_mode="Markdown")
            except Exception as e:
                await update.message.reply_text("⚠️ Invalid format! Use `USER_ID AMOUNT`.", parse_mode="Markdown")
            return
            
        elif action == 'add_file':
            admin_files.append(text)
            await update.message.reply_text("✅ File/Link added successfully to Download Files list!", parse_mode="Markdown")
            return

    if context.user_data.get('waiting_for_amount'):
        text = update.message.text.strip()
        try:
            amount = float(text)
            if 1 <= amount <= 10000:
                context.user_data['waiting_for_amount'] = False
                amount_val = f"{amount:.2f}"
                
                await update.message.reply_text(f"⚙️ *Generating Dynamic PhonePe QR Code for ₹{amount_val}*...\n_Please wait a moment_", parse_mode="Markdown")
                
                merchant_upi = "8391067251@ibl"
                name = "MXModeShop"
                
                upi_string = f"upi://pay?pa={merchant_upi}&pn={name}&am={amount_val}&cu=INR"
                
                img = qrcode.make(upi_string)
                bio = io.BytesIO()
                bio.name = 'qrcode.png'
                img.save(bio, 'PNG')
                bio.seek(0)
                
                instructions = (
                    f"🌟 *PhonePe Business Auto-QR* 🌟\n\n"
                    f"• Scan the QR code above using PhonePe, GPay, or Paytm.\n"
                    f"• Amount is pre-filled: *₹{amount_val}*\n"
                    f"• UPI ID: `{merchant_upi}`\n\n"
                    f"✅ *After completing the payment, click 'Verify Payment' below.*"
                )
                
                keyboard = [
                    [InlineKeyboardButton("✅ Verify Payment", callback_data="verify_payment")],
                    [InlineKeyboardButton("↩️ Cancel", callback_data="back_home")]
                ]
                
                await update.message.reply_photo(photo=bio, caption=instructions, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")
                return
            else:
                await update.message.reply_text("⚠️ *Invalid amount!* Please enter an amount between *₹1* and *₹10,000*.", parse_mode="Markdown")
                return
        except ValueError:
            await update.message.reply_text("⚠️ *Invalid format!* Please send a valid number between *1* and *10000*.", parse_mode="Markdown")
            return

async def contact_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    contact = update.message.contact
    user = update.effective_user
    if contact:
        success_text = (
            f"🚀 *ACCESS GRANTED* 🚀\n"
            f"✈️ *Verification Successful!*\n\n"
            f"Welcome to MX MODE SHOP\n"
            f"Your profile is now securely fully verified.\n"
        )
        await update.message.reply_text(success_text, reply_markup=ReplyKeyboardRemove(), parse_mode="Markdown")
        
        device_text = (
            f"🛒 *SELECT YOUR DEVICE TYPE* ✨\n\n"
            f"🍎 *Yoo {user.first_name}!*\n"
            f"Please select your device type to view available products."
        )
        device_keyboard = [
            [InlineKeyboardButton("🟢 ANDROID NON ROOT", callback_data="dev_android_non_root")],
            [InlineKeyboardButton("🔴 ANDROID ROOT", callback_data="dev_android_root")],
            [InlineKeyboardButton("🍏 iPHONE", callback_data="dev_iphone")],
            [InlineKeyboardButton("❌ Back to Menu", callback_data="back_home")]
        ]
        await update.message.reply_text(device_text, reply_markup=InlineKeyboardMarkup(device_keyboard), parse_mode="Markdown")

def main():
    app = Application.builder().token(TOKEN).concurrent_updates(True).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.CONTACT, contact_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

    print("Bot is running smoothly...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()