class combatant:
    def __init__(self,name,hp):
      
        # Identificação
        self.name = name

        # Progressão
        self.lv = 1
        self.exp = 0
        self.exp_next = 100

        # Status vitais
        self.hp = hp
        self.hp_max = hp

        self.mp = 50
        self.mp_max = 50

        self.vg = 100
        self.vg_max = 100

        # Atributos
        self.constituicao = 10
        self.destreza = 10
        self.forca = 10
        self.carisma = 10
        self.fe = 10
        self.inteligencia = 10
        self.sorte = 10

        # Combate
        self.agilidade = 10 #tempo de recaga ate sua vez e  chancede esquiva

    def take_damage(self, damage):
        self.hp= max(0,self.hp-damage) 
        # Aqui vamos diminuir a vida


    def heal(self, amount):
        # Aqui vamos recuperar a vida
        self.hp = min(self.hp_max , self.hp+ amount)

    def is_alive(self, ):
        # Aqui vamos recuperar a vida
        return self.hp > 0