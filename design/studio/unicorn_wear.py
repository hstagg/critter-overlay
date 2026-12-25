"""The unicorn's clothes as kit_export.py takes them (drawn in pu_wardrobe.py; the crown of flowers in pu_wear.py):
--wear unicorn_wear:beanie=beanie,scarf=scarf,glasses=glasses,flower_crown=flower_crown,cowboy_hat=cowboy_hat"""
import pu_wardrobe

ITEMS = pu_wardrobe.wardrobe('unicorn').items
ITEMS.update(flower_crown=ITEMS['head0'], glasses=ITEMS['face0'])
