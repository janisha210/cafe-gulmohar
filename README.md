# Café Gulmohar

A café website you can play with. Pick up a croissant and turn it around, order it, and watch the ticket print on the owner's screen.

**Live:** https://janisha210.github.io/cafe-gulmohar/

The café, its customers and its prices are made up. It shows what a small business could hand over to software: bookings, orders, common questions, supplier bills and the end-of-day summary.

## Try this

1. Drag any dish to turn it, add a few to your tray and place the order.
2. Type `Table for 4 at 8, one of us is vegan`, or `Aaj 8 baje 2 logon ki table chahiye`.
3. Ask something it can't know, like `Can I bring my own birthday cake?`. Answer it on the owner's side, then ask again in other words.
4. Check both supplier bills. One has a mistake in it.
5. Close the café to get the day in five lines.

## How it works

One small state object drives both sides of the page. The chat reads party size, time, day, dishes, amounts and diet from a message, asks for whatever is missing, and checks how many tables are free before it says yes. It follows written rules, not a language model.

It hands over to a person when it should: allergy questions, very large groups, and anything it doesn't know. It keeps the owner's answer for next time, except for allergies.

## The 3D

Everything was modelled and rendered with Python in Blender. There are no stock photos.

- **Opening film:** 84 frames that loop without a visible join, with a separate upright cut for phones.
- **Menu:** each of the 12 items is 36 pictures taken in a circle and packed into one image of 220 to 400 KB. Turning a dish only moves a background, so it stays smooth on a phone. Pictures load as you scroll to them.

```bash
pip install bpy pillow
python render/cafe.py item_croissant 1 28   # render one item
python render/sheet.py                      # pack the frames
```

## Run it

```bash
npm start   # then open http://localhost:8000
npm test    # 10 tests of the chat, needs Node 20 or newer
```

The lettering is [Yatra One](https://fonts.google.com/specimen/Yatra+One), under the SIL Open Font License.
