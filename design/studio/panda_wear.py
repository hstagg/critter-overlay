"""The panda's clothes as kit_export.py takes them (drawn in pu_wardrobe.py; the beanie and the glasses in pu_wear.py):
--wear panda_wear:beanie=beanie,scarf=scarf,glasses=glasses,cowboy_hat=cowboy_hat"""
import pu_wardrobe

ITEMS = pu_wardrobe.wardrobe('panda').items
ITEMS.update(glasses=ITEMS['face0'])
