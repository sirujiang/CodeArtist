const styles = {
  "sunday": "Playful Cartoon",
  "muji": "Burgundy Ink",
  "tonal": "Monochrome Print",
  "pencil": "Bold Pencil",
  "linen": "Misty Pencil",
  "crayon": "Oil Pastel",
  "wash": "Grainy Watercolor",
  "liquid": "Liquid Glass"
};
const shapes = [
  "microscope",
  "satellite",
  "robot",
  "panda",
  "dna",
  "rocket",
  "globe",
  "brain_bulb",
  "astronaut",
  "test_tubes",
  "telescope",
  "plant_cell",
  "planet",
  "anatomical_heart",
  "flask",
  "bacteria",
  "cat",
  "laptop",
  "mail_bot",
  "parcel_bot",
  "detective_bot",
  "alarm_bot",
  "repair_bot",
  "warning_bot",
  "reader_bot",
  "phone_bot",
  "sleepy_bot",
  "scout_bot",
  "drummer_bot",
  "music_bot",
  "bee_bot",
  "skater_bot",
  "windup_bot",
  "bulb_bot",
  "spring_bot",
  "orbit_bot",
  "plug_bot",
  "tripod_bot",
  "coil_bot",
  "page_bot",
  "crown_bot",
  "wheel_bot",
  "visor_bot",
  "glass_bot",
  "screen_bot",
  "tank_bot",
  "rabbit",
  "puppy",
  "frog",
  "bear",
  "hedgehog",
  "koala",
  "penguin",
  "chick",
  "pig",
  "fox",
  "cow",
  "fawn",
  "lion",
  "elephant",
  "hamster",
  "corgi",
  "sloth",
  "polar_bear",
  "otter",
  "zebra",
  "giraffe",
  "squirrel",
  "mouse",
  "raccoon",
  "turtle",
  "whale",
  "duck",
  "seal",
  "axolotl",
  "dinosaur",
  "sheep",
  "alpaca",
  "hippo",
  "shiba",
  "bow_kitten",
  "skunk",
  "bluebird",
  "tabby",
  "grizzly",
  "fennec",
  "science_book",
  "test_stand",
  "satchel",
  "graduation_cap",
  "diploma",
  "school_bus",
  "alarm_clock",
  "calculator",
  "chalkboard",
  "desk_lamp",
  "open_book",
  "pencil",
  "scissors",
  "set_square",
  "pen",
  "palette",
  "paintbrush",
  "magnifier",
  "moon",
  "comet",
  "solar_system",
  "constellation",
  "earth",
  "beaker",
  "pipette",
  "burner",
  "goggles",
  "thermometer",
  "atom",
  "magnet",
  "prism",
  "battery",
  "balance",
  "newton_cradle",
  "molecule",
  "circuit",
  "sprout",
  "lungs",
  "cell",
  "brain",
  "spring",
  "pendulum",
  "petri_dish",
  "virus",
  "radiation",
  "round_flask",
  "test_tube",
  "fossil",
  "periodic_table",
  "code_test",
  "code_monitor",
  "developer",
  "cloud_code",
  "bug_report",
  "mobile_alert",
  "browser_update",
  "not_found",
  "speedometer",
  "mobile_code",
  "graphics_tablet",
  "cloud_sync",
  "database",
  "qa_chat",
  "api_chip",
  "code_review",
  "web_search",
  "file_lock",
  "user_rating",
  "chatbot",
  "download_box",
  "data_filter",
  "web_design",
  "analytics",
  "typing",
  "lightbulb",
  "clipboard",
  "blueprint",
  "contract",
  "tactics",
  "workflow",
  "settings",
  "api_cloud",
  "languages",
  "eraser",
  "performance_chart",
  "survey",
  "coin_hourglass",
  "insurance",
  "mobile_payment",
  "deposit",
  "money_tree",
  "money_bag",
  "crown_coin",
  "coin_hands",
  "tax_puzzle",
  "strategy",
  "marketing",
  "growth_chart",
  "trophy",
  "target",
  "pie_chart",
  "medal",
  "handshake",
  "flag_holder",
  "rising_fist",
  "idea_exchange",
  "heart_plant",
  "leader",
  "brain_bolt",
  "brain_search",
  "bulb_suit",
  "sprout_mind",
  "stop_dominoes",
  "support_agent"
];
const menu = document.querySelector('.menu-toggle');
const nav = document.querySelector('#main-nav');
menu.onclick = () => {
  const open = nav.classList.toggle('open');
  menu.setAttribute('aria-expanded', open);
  menu.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
};
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && nav.classList.contains('open')) {
    menu.click();
    menu.focus();
  }
});
const bar = document.querySelector('.versions');
const grid = document.querySelector('#icons');
const dialog = document.querySelector('dialog');
dialog.querySelector('button').onclick = () => dialog.close();
dialog.onclick = e => { if (e.target === dialog) dialog.close(); };
const images = shapes.map((id, i) => {
  const button = document.createElement('button');
  const img = new Image(384, 384);
  img.loading = i < 16 ? 'eager' : 'lazy';
  img.alt = id.replaceAll('_', ' ').replace(/^./, c => c.toUpperCase());
  if (['dna','qa_chat','api_chip','api_cloud'].includes(id))
    img.alt = img.alt.replace(/^\w+/, s => s.toUpperCase());
  button.title = img.alt;
  button.append(img);
  button.onclick = () => {
    dialog.querySelector('img').src = img.src;
    dialog.querySelector('h2').textContent = img.alt;
    dialog.querySelector('p').textContent = bar.querySelector('[aria-pressed=true]').textContent;
    dialog.showModal();
  };
  grid.append(button);
  return img;
});
for (const [key, label] of Object.entries(styles)) {
  const button = document.createElement('button');
  button.textContent = label;
  button.onclick = () => {
    for (const b of bar.children) b.setAttribute('aria-pressed', b === button);
    images.forEach((img, i) => img.src = 'assets/science/' + key + '/' + shapes[i] + '.webp');
  };
  bar.append(button);
}
bar.firstElementChild.click();
