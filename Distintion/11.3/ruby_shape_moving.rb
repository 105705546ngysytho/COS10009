
require 'gosu'

SCREEN_HEIGHT = 400
SCREEN_WIDTH = 400

class GameWindow < Gosu::Window
  def initialize
    super(SCREEN_WIDTH, SCREEN_HEIGHT)
    self.caption = "Gosu Example"

    @done = false
    @is_blue = true
    @x = 30
    @y = 30
    @size = 60
  end

  def update
    close if @done

    if button_down?(Gosu::KB_LEFT)
      @x -= 3
    end

    if button_down?(Gosu::KB_RIGHT)
      @x += 3
    end

    if button_down?(Gosu::KB_UP)
      @y -= 3
    end

    if button_down?(Gosu::KB_DOWN)
      @y += 3
    end

    @x = [[@x, 0].max, SCREEN_WIDTH - @size].min
    @y = [[@y, 0].max, SCREEN_HEIGHT - @size].min
  end

  def draw
    Gosu.draw_rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, Gosu::Color::BLACK)

    if @is_blue
      color = Gosu::Color.rgb(0, 128, 255)
    else
      color = Gosu::Color.rgb(255, 100, 0)
    end

    Gosu.draw_rect(@x, @y, @size, @size, color)
  end

  def button_down(id)
    if id == Gosu::KB_ESCAPE
      @done = true
    end

    if id == Gosu::KB_SPACE
      @is_blue = !@is_blue
    end

    if id == Gosu::KB_W
      @size = [@size + 10, 120].min
    end

    if id == Gosu::KB_Q
      @size = [@size - 10, 0].max
    end
  end
end

window = GameWindow.new
window.show
