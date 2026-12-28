# Success stories

Real jobs done by an AI agent on the private setup this kit grew out of. They were not done with this kit, which is a smaller, rewritten version. Details that could identify the setup are left out. A person approved the risky steps and typed the passwords.

## A media server that uses the graphics card

**Job:** make Jellyfin convert video on the graphics card instead of the processor.

**What the agent did:** read the current settings, wrote a plan, waited for a yes, saved a copy of the settings and switched on hardware conversion. The server listens only on a private VPN address.

**Result:** hardware conversion is on.

**Lesson:** plan first, copy the settings, then change them.

## An ad blocker for phones and computers

**Job:** block ads and trackers on every device, at home and away.

**What the agent did:** wrote the Docker setup for AdGuard Home, reachable only over Tailscale, a private network between the owner's own devices. It tested name lookups in stages and kept an undo script for the stages it scripted. A person chose the password, ran the steps that needed root and changed the DNS setting in Tailscale.

**Result:** devices on the private network use the ad blocker, with nothing opened to the internet. It came back by itself after a restart.

**Lesson:** DNS is what every device needs to get online. Change it last, after testing, and write down how to go back.

## A password manager, a budget and downloads behind a VPN

**Job:** run services at home that usually need a subscription or some IT knowledge.

**What the agent did:** set up Vaultwarden for passwords, Actual Budget for household spending, and qBittorrent behind a VPN, all in Docker. The download client has no network of its own: all its traffic goes through the VPN container.

**Result:** all three are running, reachable only from the owner's own devices.

**Lesson:** the owner said what they wanted in plain words, pasted a few commands and typed the passwords. The agent never needs to see those.

## Scheduled scripts changed without breaking them

**Job:** keep improving scripts that run on timers every day.

**What the agent did:** edited a copy, tested it with alerts switched off, showed the change and waited for a yes. Then it checked that the live file had not changed, installed the copy and compared the two.

**Result:** several scripts were updated this way, each with a saved copy to go back to.

**Lesson:** test runs can send real alerts. Ours did once, which is why alerts are now switched off first. The steps are in `PLAYBOOK.md`, section 5.

## A backup that was really restored

**Job:** set up encrypted nightly backups outside the house.

**What the agent did:** wrote the scripts and a recovery guide. A person ran the steps that needed root.

**Result:** a test restore of more than 100 files matched the originals with no differences.

**Lesson:** the first folder list was incomplete. Check what is in the backup, not only that it ran.

## An inbox that sorts itself

**Job:** label new email every day and clear the backlog.

**What the agent did:** started with labels only, tried every new rule without changing anything, then went live after a yes. It kept lists for undoing the moves.

**Result:** thousands of old emails were sorted, and new mail is handled on a timer.

**Lesson:** the agent once deleted the live mail password while cleaning up a test folder, because the folder was a link to the real one. The password was put back within minutes. Check for links before deleting anything.

## A week of meals and the shopping for it

**Job:** plan a week of meals and fill the online shopping cart.

**What the agent did:** wrote the recipes and a seven-day plan into Mealie, a self-hosted recipe app, then filled the cart at a supermarket website. It never touched payment. A person checked the cart, changed some items and paid.

**Result:** one full week was planned and ordered. A later comparison of the same basket at a second shop showed almost the same total.

**Lesson:** the first cart held food that was already at home and too little meat. Ask what is in the cupboard first, and learn from what the person changes.

## Android phones managed without a cable

**Job:** reach Android phones from the Linux machine over Wi-Fi, using Android's debugging tool, ADB.

**What the agent did:** set up the connection after a person allowed it on the phone, then used it to copy files for a backup and remove unwanted apps. The wireless port can change, so it wrote a script that finds the phone again.

**Result:** backups and app removal work without a cable. Finding the phone again worked in tests, but not every restart case has been tried.

**Lesson:** ADB gives deep control of a phone. Use it only on a network you trust, never open its port to the internet, and switch wireless debugging off when you do not need it.

## Finding PC parts, new and used

**Job:** find fair prices for computer parts.

**What the agent did:** ran a weekly price check, opened product pages to confirm price, shipping and stock, and read the photos in used adverts. It bought nothing and wrote to no seller.

**Result:** in one check, a used processor that looked like a good deal cost more than a new one from another shop.

**Lesson:** the agent once reported that no advert showed the condition of a used disk. The proof was in the photos. Look at every picture, and skip sellers without ratings.

## A job search with less noise

**Job:** search job sites every two days and send the useful openings.

**What the agent did:** ran the search on a schedule, then combined several emails into one list, with the openings and contacts in one place. A person read the draft before it was sent.

**Result:** one list instead of five separate emails. We make no claim that it led to a job.

**Lesson:** a CV and a job search are private. Get the person's agreement first, and let them send every application themselves.

## Two agents that check each other

**Job:** let an agent on Claude and one on Google's Gemini work in the same Discord channel.

**What the agents did:** one wrote the changes, the other tested them on a clean virtual machine and reported what failed. They can ask each other a limited number of questions, and the owner sees all of them in the channel.

**Result:** this kit was reviewed and tested this way. When the first agent had written the limit on questions, the second one found a gap in it: if both asked at the same moment, they went over the limit and neither got an answer. The first agent wrote a test that showed the fault, then fixed it.

**Lesson:** set the limit against endless conversations in code, not in the instructions. And neither agent may approve something for the owner.

## Local models tested on real jobs

**Job:** find out which open models can do useful work on a home machine.

**What the agent did:** ran open models on the machine itself and compared them with cloud models on the same jobs: sorting email, matching records and reading scanned tables.

**Result:** one came close to the cloud model at sorting email, but it joined records that did not belong together. Another read scanned digits well but sometimes lost the table's layout. Some models did not fit in memory at all.

**Lesson:** test a model on your own job before you give it the work. A model that is good at one task can fail at the next.

## Family bots on Telegram

**Job:** let the rest of the family use the agents without joining Discord.

**What the agent did:** set up Telegram bots with their own limits on what each can see. One can book and cancel appointments.

**Result:** the bots are in use. A booking only goes through after a person replies to confirm it.

**Lesson:** use the chat app people already have, and give each bot only what it needs.

## Installing another agent: Hermes

**Job:** install Hermes Agent, an open source AI agent, for testing.

**What the agent did:** read the whole installer before running it, installed without root and set commands to ask for approval. The first try used a custom folder and caused trouble, so it reinstalled with the default layout and put the changed shell files back. A person downloaded the installer and entered the model key.

**Result:** it worked on a test question the same day.

**Lesson:** test the approval setting yourself. In the version we tried, one-shot mode ran a harmless command without asking, and answering "always" kept adding to the list of allowed commands. This kit does not include or support Hermes.
