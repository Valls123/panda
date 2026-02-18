import arcade
import arcade.gui
from pytmx import load_pygame

SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
SCREEN_TITLE = "Kung Fu Panda"
TILE_SCALING = 1.0

GROUND_LAYER = "Ground"
WALLS_LAYER = "Walls"
OBJECTS_LAYER = "Objects"
MASK_LAYER = "Mask"

TILE_SAND = "sand"
TILE_WALL = "wall"
TILE_BAMBOO = "bamboo"
TILE_EXIT = "exit"
TILE_MASK = "mask_exit"
TILE_COLLISION = "collisions"

MOVEMENT_SPEED = 4

class Panda(arcade.Sprite):
    def __init__(self, filename, scale):
        super().__init__(filename, scale)
        self.set_hit_box(self.get_hit_box())
        self.speed = MOVEMENT_SPEED

class GridGame(arcade.Window):
    def __init__(self, width, height, title):
        super().__init__(width, height, title)
        self.wall_list = None
        self.ground_list = None
        self.bamboo_list = None
        self.mask_list = None
        self.exit_list = None
        self.player_list = None
        self.player_sprite = None
        self.physics_engine = None
        self.score = 0
        self.end = False
        self.level_complete = False
        self.victory_timer = 0
        self.exit_pos = None
        self.mask_tile = None
        self.fanfares = None
        try:
            self.fanfares = arcade.load_sound("fanfares.wav")
        except:
            print("fanfares.wav not found")
        self.tmx_data = None
        self.batch = arcade.gui.UIManager()
        self.batch.enable()

    def setup(self):
        self.player_list = arcade.SpriteList()
        self.wall_list = arcade.SpriteList()
        self.ground_list = arcade.SpriteList()
        self.bamboo_list = arcade.SpriteList()
        self.mask_list = arcade.SpriteList()
        self.exit_list = arcade.SpriteList()

        try:
            self.tmx_data = load_pygame("level.tmx")
            print(f"Map loaded: {self.tmx_data.width}x{self.tmx_data.height}")
        except Exception as e:
            print(f"Error loading map: {e}")
            self.create_test_map()
            return

        tile_width = self.tmx_data.tilewidth
        tile_height = self.tmx_data.tileheight

        try:
            ground_layer = self.tmx_data.get_layer_by_name(GROUND_LAYER)
            for x, y, image in ground_layer.tiles():
                sprite = arcade.Sprite()
                sprite.center_x = x * tile_width + tile_width // 2
                sprite.center_y = y * tile_height + tile_height // 2
                sprite.texture = arcade.Texture(str(id(image)), image)
                self.ground_list.append(sprite)
            print(f"Ground tiles: {len(self.ground_list)}")
        except:
            print(f"Layer {GROUND_LAYER} not found")

        try:
            walls_layer = self.tmx_data.get_layer_by_name(WALLS_LAYER)
            for x, y, image in walls_layer.tiles():
                props = self.tmx_data.get_tile_properties(x, y, 0)
                sprite = arcade.Sprite()
                sprite.center_x = x * tile_width + tile_width // 2
                sprite.center_y = y * tile_height + tile_height // 2
                sprite.width = tile_width
                sprite.height = tile_height
                if image:
                    sprite.texture = arcade.Texture(str(id(image)), image)
                self.wall_list.append(sprite)
            print(f"Wall tiles: {len(self.wall_list)}")
        except:
            print(f"Layer {WALLS_LAYER} not found")

        try:
            objects_layer = self.tmx_data.get_layer_by_name(OBJECTS_LAYER)
            for x, y, image in objects_layer.tiles():
                props = self.tmx_data.get_tile_properties(x, y, 0)
                tile_type = props.get('type', '') if props else ''
                if tile_type == TILE_BAMBOO:
                    sprite = arcade.Sprite()
                    sprite.center_x = x * tile_width + tile_width // 2
                    sprite.center_y = y * tile_height + tile_height // 2
                    sprite.texture = arcade.Texture(str(id(image)), image)
                    self.bamboo_list.append(sprite)
                elif tile_type == TILE_EXIT:
                    self.exit_pos = (
                        x * tile_width + tile_width // 2,
                        y * tile_height + tile_height // 2
                    )
                    sprite = arcade.Sprite()
                    sprite.center_x = self.exit_pos[0]
                    sprite.center_y = self.exit_pos[1]
                    sprite.width = tile_width
                    sprite.height = tile_height
                    self.exit_list.append(sprite)
            print(f"Bamboo tiles: {len(self.bamboo_list)}")
        except:
            print(f"Layer {OBJECTS_LAYER} not found")

        try:
            mask_layer = self.tmx_data.get_layer_by_name(MASK_LAYER)
            for x, y, image in mask_layer.tiles():
                props = self.tmx_data.get_tile_properties(x, y, 0)
                tile_type = props.get('type', '') if props else ''
                if tile_type == TILE_MASK:
                    sprite = arcade.Sprite()
                    sprite.center_x = x * tile_width + tile_width // 2
                    sprite.center_y = y * tile_height + tile_height // 2
                    sprite.texture = arcade.Texture(str(id(image)), image)
                    self.mask_list.append(sprite)
                    self.mask_tile = sprite
            print(f"Mask tiles: {len(self.mask_list)}")
        except:
            print(f"Layer {MASK_LAYER} not found")

        try:
            self.player_sprite = Panda("panda_mini.png", TILE_SCALING)
            start_x = self.tmx_data.width * tile_width // 2
            start_y = self.tmx_data.height * tile_height // 2
            self.player_sprite.center_x = start_x
            self.player_sprite.center_y = start_y
            self.player_list.append(self.player_sprite)
        except Exception as e:
            print(f"Error loading panda: {e}")
            self.player_sprite = arcade.SpriteCircle(20, arcade.color.RED)
            self.player_sprite.center_x = SCREEN_WIDTH // 2
            self.player_sprite.center_y = SCREEN_HEIGHT // 2
            self.player_list.append(self.player_sprite)

        self.physics_engine = arcade.PhysicsEngineSimple(
            self.player_sprite, self.wall_list
        )
        self.score = len(self.bamboo_list)
        self.end = False
        self.level_complete = False
        self.victory_timer = 0

    def create_test_map(self):
        print("Creating test map...")
        tile_size = 32
        for x in range(0, SCREEN_WIDTH, tile_size):
            for y in range(0, SCREEN_HEIGHT, tile_size):
                sprite = arcade.SpriteSolidColor(tile_size, tile_size, arcade.color.SAND)
                sprite.center_x = x + tile_size // 2
                sprite.center_y = y + tile_size // 2
                self.ground_list.append(sprite)
        for y in range(0, SCREEN_HEIGHT, tile_size):
            sprite = arcade.SpriteSolidColor(tile_size, tile_size, arcade.color.BROWN)
            sprite.center_x = tile_size // 2
            sprite.center_y = y + tile_size // 2
            self.wall_list.append(sprite)
        for y in range(0, SCREEN_HEIGHT, tile_size):
            sprite = arcade.SpriteSolidColor(tile_size, tile_size, arcade.color.BROWN)
            sprite.center_x = SCREEN_WIDTH - tile_size // 2
            sprite.center_y = y + tile_size // 2
            self.wall_list.append(sprite)
        for x in range(0, SCREEN_WIDTH, tile_size):
            sprite = arcade.SpriteSolidColor(tile_size, tile_size, arcade.color.BROWN)
            sprite.center_x = x + tile_size // 2
            sprite.center_y = tile_size // 2
            self.wall_list.append(sprite)
        for x in range(0, SCREEN_WIDTH, tile_size):
            sprite = arcade.SpriteSolidColor(tile_size, tile_size, arcade.color.BROWN)
            sprite.center_x = x + tile_size // 2
            sprite.center_y = SCREEN_HEIGHT - tile_size // 2
            self.wall_list.append(sprite)
        bamboo_positions = [(300, 300), (500, 400), (600, 200)]
        for pos in bamboo_positions:
            sprite = arcade.SpriteSolidColor(tile_size, tile_size, arcade.color.GREEN)
            sprite.center_x = pos[0]
            sprite.center_y = pos[1]
            self.bamboo_list.append(sprite)
        self.exit_pos = (SCREEN_WIDTH - tile_size * 2, tile_size * 2)
        sprite = arcade.SpriteSolidColor(tile_size, tile_size, arcade.color.GRAY)
        sprite.center_x = self.exit_pos[0]
        sprite.center_y = self.exit_pos[1]
        self.mask_list.append(sprite)
        self.mask_tile = sprite
        self.player_sprite = Panda("panda_mini.png", TILE_SCALING)
        self.player_sprite.center_x = SCREEN_WIDTH // 2
        self.player_sprite.center_y = SCREEN_HEIGHT // 2
        self.player_list.append(self.player_sprite)

    def on_draw(self):
        self.clear()
        self.ground_list.draw()
        self.wall_list.draw()
        self.bamboo_list.draw()
        if not self.level_complete:
            self.mask_list.draw()
        else:
            if self.exit_pos:
                arcade.draw_circle_filled(
                    self.exit_pos[0], self.exit_pos[1], 16, arcade.color.GOLD
                )
        self.player_list.draw()
        score_text = f"Bamboo: {len(self.bamboo_list)}"
        arcade.draw_text(score_text, 10, SCREEN_HEIGHT - 30, arcade.color.WHITE, 20)
        if self.victory_timer > 0:
            arcade.draw_rectangle_filled(
                SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                SCREEN_WIDTH, SCREEN_HEIGHT,
                (0, 0, 0, 150)
            )
            victory_text = "LEVEL COMPLETE!"
            arcade.draw_text(
                victory_text,
                SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2,
                arcade.color.GOLD, 50,
                anchor_x="center", anchor_y="center"
            )

    def on_update(self, delta_time):
        if self.end or self.victory_timer > 0:
            self.victory_timer -= delta_time
            return
        self.physics_engine.update()
        bamboo_hit = arcade.check_for_collision_with_list(
            self.player_sprite, self.bamboo_list
        )
        for bamboo in bamboo_hit:
            bamboo.remove_from_sprite_lists()
            self.score = len(self.bamboo_list)
        if len(self.bamboo_list) == 0 and not self.level_complete:
            self.level_complete = True
            if self.mask_tile:
                self.mask_tile.remove_from_sprite_lists()
        if self.level_complete and self.exit_pos:
            exit_sprite = arcade.Sprite()
            exit_sprite.center_x = self.exit_pos[0]
            exit_sprite.center_y = self.exit_pos[1]
            exit_sprite.width = 32
            exit_sprite.height = 32
            if arcade.check_for_collision(self.player_sprite, exit_sprite):
                self.victory()

    def victory(self):
        self.victory_timer = 3.0
        self.end = True
        if self.fanfares:
            arcade.play_sound(self.fanfares)
        print("Level complete!")

    def on_key_press(self, key, modifiers):
        if self.end or self.victory_timer > 0:
            return
        if key == arcade.key.LEFT:
            self.player_sprite.change_x = -MOVEMENT_SPEED
        elif key == arcade.key.RIGHT:
            self.player_sprite.change_x = MOVEMENT_SPEED
        elif key == arcade.key.UP:
            self.player_sprite.change_y = MOVEMENT_SPEED
        elif key == arcade.key.DOWN:
            self.player_sprite.change_y = -MOVEMENT_SPEED
        elif key == arcade.key.R:
            self.setup()
        elif key == arcade.key.ESCAPE:
            arcade.close_window()

    def on_key_release(self, key, modifiers):
        if key == arcade.key.LEFT or key == arcade.key.RIGHT:
            self.player_sprite.change_x = 0
        elif key == arcade.key.UP or key == arcade.key.DOWN:
            self.player_sprite.change_y = 0

def setup_game(width=960, height=640, title="Kung Fu Panda"):
    game = GridGame(width, height, title)
    game.setup()
    return game

def main():
    setup_game(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    arcade.run()

if __name__ == "__main__":
    main()