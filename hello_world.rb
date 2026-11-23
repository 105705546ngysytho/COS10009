# hello_world.rb
# Read the user's name and age from the terminal, then print them out.
# Run with: ruby hello_world.rb

# Ask the user for their name.
print "Enter your name: "

# Read the name
name = gets.chomp

# Print a hello message
puts "Hello, #{name}!"

# Ask the user for their age
print "Enter your age: "

# Read the age
age = gets.chomp

# Print the age
puts "You are #{age} years old"