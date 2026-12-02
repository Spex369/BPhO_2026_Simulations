import pygame
import sys
import random
import math

pygame.init()

COULOMB = 8.99 # all charges are given in nano coulombs
WINDOW_DIMENS = 640

screen = pygame.display.set_mode((WINDOW_DIMENS, 2*WINDOW_DIMENS//3))
clock = pygame.time.Clock()

pressed = False
text = pygame.font.SysFont("arial", 10)

class pointCharge:
    def __init__(self, pos : tuple, charge : int, tile : tuple): # all point charges will have radius of 0.
        self.pos = pos
        self.Q = charge
        self.tile = tile

class point:
    def __init__(self, position : tuple, vectorField : pygame.Vector2, fieldStrength : int, color, rect):
        self.pos = position
        self.vec = vectorField
        self.strength = fieldStrength
        self.color = color
        self.rect = rect

class simulate:
    def __init__(self, pos : tuple, dimensions : int, res : int):
        self.pos = pos
        self.dimens = dimensions
        self.res = res
        self.charges = []
        self.points : list[point] = []
        self.chargesPos : list[tuple] = []
        self.tileSize : int = self.dimens/(res ** (1/2)) # res is the total num of tiles. The screen is a square, so res^1/2 = how many tiles per line. (Length of line)/(tiles per line) = length of one tile.
        self.startColor = pygame.Color((225, 0, 0))
        self.endColor = pygame.Color((0, 0, 255))

    def run(self):
        global recur
        self.fieldColorScale(self.res)
        mousePos = pygame.mouse.get_pos()

        for i in self.charges: # checks each charge
            if i.Q > 0:
                if (i.pos[0] + 2 >= mousePos[0] >= i.pos[0] - 2) and (i.pos[1] + 2 >= mousePos[1] >= i.pos[1] - 2):
                    self.forces(self.charges, i)
                    drawText(f"Charge = {i.Q} nC", text, "green", (10+self.pos[0], 10+self.pos[1])) # Draws text for charge in top left
                    pygame.draw.circle(screen, "black", i.pos, 7)
                color = "white"
            elif i.Q < 0:
                if (i.pos[0] + 2 >= mousePos[0] >= i.pos[0] - 2) and (i.pos[1] + 2 >= mousePos[1] >= i.pos[1] - 2):
                    self.forces(self.charges, i)
                    drawText(f"Charge = {i.Q} nC", text, "green", (10+self.pos[0], 10+self.pos[1])) # Draws text for charge in top left
                    pygame.draw.circle(screen, "white", i.pos, 5)
                color = "black"
            

            thisTile=self.tileIndex(i.pos)
            for j in range(3):
                for k in range(3):
                    recur = 0
                    self.drawFieldLines(self.points[thisTile[1]+(j-1)][thisTile[0]+(k-1)].pos, abs(i.Q)/i.Q)

            pygame.draw.circle(screen, color, i.pos, 4)
    
    def fieldStrength (self, pos : tuple, pCharges : list[pointCharge], maxDist): # checks every tile and calculates the electric field strength experienced by the tile at pos.
        totalE = 0
        vector = [0, 0]
        for charge in pCharges:
            deltaX = (pos[0] - charge.pos[0])/250
            deltaY = (pos[1] - charge.pos[1])/250
            r_squared = deltaX**2 + deltaY**2

            distance = min(maxDist, r_squared)
            if distance == 0:
                break
            totalE += int((charge.Q/(distance)))

            if charge.pos != pos:
            # Finding direction of force at each point ----------------
                    vector += pygame.math.Vector2(deltaX, -deltaY)*(abs(charge.Q)/charge.Q)/(distance**1/2)
            # ---------------------------------------------------------

        return [max(min(totalE, 99), -99), pygame.math.Vector2(vector)] #[mag, normalized vector direction]

    def forces(self, pCharges : list[pointCharge], thisCharge): # generates an arrow to all charges.
        for charge in pCharges:
            if charge != thisCharge: # avoiding division by zero and such by not checking current charge
                distance_sqrd = ((charge.pos[0] - thisCharge.pos[0]) ** 2) + ((charge.pos[1] - thisCharge.pos[1]) ** 2)
                force = (thisCharge.Q * charge.Q * COULOMB)/(distance_sqrd)
                midPoint = ((charge.pos[0] - thisCharge.pos[0])//2 + thisCharge.pos[0], (charge.pos[1] - thisCharge.pos[1])//2 + thisCharge.pos[1])

                pygame.draw.line(screen, (20, 20, 20), thisCharge.pos, charge.pos, 2) # line to charge
                drawText(f"{force:.2e} N", text, "green", midPoint) # gets the midpoint of the line and draws the text for force there. +ive F means repulsion.
                self.drawArrow(midPoint, (20, 20, 20), math.atan2((thisCharge.pos[1] - charge.pos[1]), (thisCharge.pos[0] - charge.pos[0])), abs(force)/force, 30) # lineAngle : finds the angle of the line to the horizontal (-pi to pi radians), direct : sign of force decides if arrow points towards or away.

    def createCharge(self, pos : tuple, charge : int): # pos is global coord
        self.chargesPos = [x.pos for x in self.charges] # put the pos of all of the charges in a comprehensible list

        if (((self.pos[0] + self.dimens) >= pos[0] >= self.pos[0]) and (((self.pos[1] + self.dimens) >= pos[1] >= self.pos[1]))) and pos not in self.chargesPos: # generic  "in the desired simulation space" verification.
            self.charges.append(pointCharge(pos, charge, self.tileIndex(pos)))

    def drawArrow(self, pos : tuple, color, lineAngle : float, direct, size):
        angleFromLine = math.pi/9 # radians
        first_branch_end_pos = (direct * size*math.cos(lineAngle + angleFromLine) + pos[0], direct * size*math.sin(lineAngle + angleFromLine) + pos[1])
        second_branch_end_pos = (direct * size*math.cos(lineAngle - angleFromLine) + pos[0], direct * size*math.sin(lineAngle - angleFromLine) + pos[1])
        pygame.draw.line(screen, color, pos, first_branch_end_pos, 2) # pos is global coord
        pygame.draw.line(screen, color, pos, second_branch_end_pos, 2)

    def fieldColorScale(self, res : int): # seperates the screen in a series of tiles, according to the desired resolution of field and the size of the window. The center of each tile is the pixel whose electric field strength represents the tile's.
        electricFieldStrength = 0
        self.points = []

        for line in range(int(res**(1/2))):
            lineList = []
            for tile in range(int(res**(1/2))):

                centerPos = (tile*self.tileSize + self.tileSize//2 + self.pos[0], line*self.tileSize + self.tileSize//2 + self.pos[1]) # center pos = self.tileSize/2 + (number of tiles before it in the X or in the Y) + co-ord of leftmost or highest point (to have position inside sim)
                electricField = self.fieldStrength(centerPos, self.charges, 3)
                electricFieldStrength = electricField[0]
                
                color = pygame.Color.lerp(self.startColor, self.endColor, max(min((electricFieldStrength+50), 99), 1)/100) # interpolate between two colours, where the normal value (0 to 1) is the electric potential divided by the scale maximum.
                tileRect = pygame.rect.Rect(tile*self.tileSize + self.pos[0], line*self.tileSize + self.pos[1], self.tileSize, self.tileSize)
                pygame.draw.rect(screen, color, tileRect)
                lineList.append(point(centerPos, vectorField=electricField[1], fieldStrength=electricFieldStrength, color=color, rect=tileRect))
            self.points.append(lineList)

    def tileIndex(self, pos): # pos is global coord
        return (int((pos[0] - self.pos[0])/self.tileSize), int((pos[1] - self.pos[1])/self.tileSize))

    def drawFieldLines(self, pos, chargeMag): # pos is global coord
        global recur

        vector = self.points[self.tileIndex(pos)[1]][self.tileIndex(pos)[0]].vec # when i=0, we take the tile before it (0-1). When i=1, we take the tile of the with same x as the charge etc
        startPos = pos
        endPos = (startPos[0] + 10*math.cos(vector.angle_rad)*chargeMag, startPos[1] - 10*math.sin(vector.angle_rad)*chargeMag)
        pygame.draw.line(screen, (30, 30, 30), startPos, endPos)
        recur += 1

        if recur > 50:
            return
        elif recur % 10 == 0:
            self.drawArrow(pos, (30, 30, 30), -vector.angle_rad, 1, 10)
        if (((self.pos[0] + self.dimens) >= endPos[0] >= self.pos[0]) and (((self.pos[1] + self.dimens) >= endPos[1] >= self.pos[1]))): # generic  "in the desired simulation space" verification.
            self.drawFieldLines(endPos, chargeMag)

class Scale:
    def __init__(self, pos, height, width, endColor, startColor):
        self.height = height
        self.pos = pos
        self.width = width
        self.startColor = startColor
        self.endColor = endColor

    def drawScale(self):
        for i in range(64): # constructing the electric field strength scale
            scaleRect = pygame.rect.Rect(self.pos[0], self.pos[1]+i*5, 30, 5)
            rectColor = 1-max(min(i//2, 31), 1)/32
            pygame.draw.rect(screen, pygame.Color.lerp(self.startColor, self.endColor, rectColor), scaleRect)

            if (i%8) == 0 and i > 0:
                pygame.draw.line(screen, "black", (self.pos[0], self.pos[1]+i*5 ), (self.pos[0] + 5, self.pos[1]+i*5), 1)
                pygame.draw.line(screen, "black", (self.pos[0] + 25, self.pos[1]+i*5 ), (self.pos[0] + 30, self.pos[1]+i*5), 1)
                drawText(f"{(rectColor * 100 - 50)*8.99:.1f}", text, "black", (self.pos[0] + 32, 24+i*5))
        
        pygame.draw.line(screen, "black", (self.pos[0], self.pos[1]-1), (self.pos[0] + 5, self.pos[1]-1), 2) # first graduation line left
        pygame.draw.line(screen, "black", (self.pos[0] + 25, self.pos[1]-1), (self.pos[0] + 30, self.pos[1]-1), 2) # first graduation line right
        pygame.draw.line(screen, "black", (self.pos[0], self.pos[1]+64*5), (self.pos[0] + 5, self.pos[1]+64*5), 2) # last graduation line left
        pygame.draw.line(screen, "black", (self.pos[0] + 25, self.pos[1]+64*5), (self.pos[0] + 30, self.pos[1]+64*5), 2) # last graduation line right

        pygame.draw.line(screen, "black", (self.pos[0], self.pos[1]), (self.pos[0], self.pos[1]+64*5), 2) # side of bar left
        pygame.draw.line(screen, "black", (self.pos[0] + 29, self.pos[1]), (self.pos[0] + 29, self.pos[1]+64*5), 2) # side of bar right
        drawText(f"{(rectColor * -100 + 50)*8.99:.1f}", text, "black", (self.pos[0] + 32, self.pos[1] - 6)) # first electric field strength reading
        drawText(f"{(rectColor * 100 - 50)*8.99:.1f}", text, "black", (self.pos[0] + 32, (self.pos[1] - 6)+64*5)) # last electric field strength reading
        drawText("Electric Field Strength (x10^-1 N/C)", text, "black", (self.pos[0] - 55, self.pos[1] - 20)) # last electric field strength reading

        self.colourSelect()
    
    def colourSelect(self):
        mousePos = pygame.mouse.get_pos()

        for i in range(64):
            if (self.pos[0]+self.width >= mousePos[0] >= self.pos[0]) and (self.pos[1]+(i+1)*5 >= mousePos[1] > self.pos[1]+i*5):
                scaleRectBorder = pygame.rect.Rect(self.pos[0]-3, self.pos[1]+i*5-3, 36, 11)
                scaleRect = pygame.rect.Rect(self.pos[0], self.pos[1]+i*5, 30, 5)
                rectColor = 1-max(min(i//2, 31), 1)/32

                pygame.draw.rect(screen, "white", scaleRectBorder, 3)
                pygame.draw.rect(screen, pygame.Color.lerp(self.startColor, self.endColor, rectColor), scaleRect)

                drawText(f"{(rectColor * 100 - 50)*8.99:.1f}", text, "black", (self.pos[0] - 50, self.pos[1]+i*5-3))

class Button:
    def __init__(self, pos, width, height):
        self.pos = pos
        self.width = width
        self.height = height
        self.clicked = False
        self.buttonRect = pygame.Rect(pos[0], pos[1], width, height)

    def Click(self, mousePos):
        if (self.pos[0]+self.width >= mousePos[0] >= self.pos[0]) and (self.pos[1]+self.height >= mousePos[1] >= self.pos[1]):
            self.clicked = True

    def drawButton(self):
        if not self.clicked:
            pygame.draw.rect(screen, (210, 210, 210), self.buttonRect)
        else:
            pygame.draw.rect(screen, (160, 160, 160), self.buttonRect)
            simulation.charges = []
        drawText("Reset", text, "black", (self.pos[0]+5, self.pos[1]+3))

def drawText(text, font, colour, pos):
    screen.blit(font.render(text, True, colour), pos)

simulation = simulate((30,30), 320, 25600)
scale = Scale((WINDOW_DIMENS - 150, 30), 320, 30, simulation.startColor, simulation.endColor)
resetButton = Button((30, 2*WINDOW_DIMENS//3 - 50), 50, 20)

while True:
    screen.fill((90, 90, 90))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
        elif (event.type == pygame.MOUSEBUTTONDOWN) and (not pressed): # generic "create only on frame where pressed" verfification.
            pressed = True
            mousePos = pygame.mouse.get_pos()
            simulation.createCharge(mousePos, int(random.choice([random.uniform(-4, -1),random.uniform(1, 4)])))
            resetButton.Click(mousePos)
        elif event.type == pygame.MOUSEBUTTONUP:
            resetButton.clicked = False
            pressed = False

    simulation.run()
    scale.drawScale()
    resetButton.drawButton()
    pygame.display.update()

    clock.tick(60)
