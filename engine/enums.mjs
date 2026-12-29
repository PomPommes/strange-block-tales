const l = s => s.split(' ');
export const E = {
  set: l('kitchen bedroom living_room classroom school_hall street park shop forest rooftop beach basement'),
  time: l('day sunset night'),
  move: l('static push_in pull_out pan_left pan_right orbit shake'),
  framing: l('wide medium close'),
  spot: l('left center right back_left back_right front_left front_right'),
  emotion: l('neutral happy sad scared angry shocked smug crying suspicious laughing'),
  action: l('idle walk run jump point wave sit lie_down hold cheer cower fall shadow_act'),
  prop: l('suitcase box door bed table chair lamp book phone cake bucket sign tree car balloon key mirror clock ball trash_can monster gate'),
  effect: l('none speed_lines flash fog sparkle dark_vignette'),
  hair: l('short messy long bun ponytail curly bald cap beanie hood'),
  top: l('hoodie tshirt jacket dress apron uniform'),
  accessory: l('none glasses bow backpack scarf crown hat'),
};
