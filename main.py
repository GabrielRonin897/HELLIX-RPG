
from personagens.personagem  import Combatant
arthur = Combatant("Arthur",10)

arthur.take_damage(30)

print(arthur.name)
print(arthur.hp)

arthur.heal(10)

print(arthur.hp)

print(arthur.is_alive())