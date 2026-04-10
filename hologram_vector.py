import cv2
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *

# --- 1. SETTINGS ---
CAMERA_INDEX = 0 
SWING_X = 15.0    
SWING_Y = 12.0    
FLUIDITY = 0.15   

# --- 2. SETUP TRACKER ---
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
cap = cv2.VideoCapture(CAMERA_INDEX)

def draw_static_axes():
    glLineWidth(3)
    glBegin(GL_LINES)
    glColor3f(1, 0, 0); glVertex3f(0, 0, 0); glVertex3f(3, 0, 0) # X
    glColor3f(0, 1, 0); glVertex3f(0, 0, 0); glVertex3f(0, 3, 0) # Y
    glColor3f(0, 0, 1); glVertex3f(0, 0, 0); glVertex3f(0, 0, 3) # Z
    glEnd()

    # Floor Grid
    glLineWidth(1)
    glColor3f(0.2, 0.2, 0.2)
    glBegin(GL_LINES)
    for i in range(-5, 6):
        glVertex3f(i, 0, -5); glVertex3f(i, 0, 5)
        glVertex3f(-5, 0, i); glVertex3f(5, 0, i)
    glEnd()

def draw_fixed_vector():
    """Draws the yellow vector at a fixed 45-degree angle."""
    glLineWidth(5)
    glBegin(GL_LINES)
    glColor3f(1, 1, 0)
    glVertex3f(0, 0, 0)         # Start at Origin
    glVertex3f(1.5, 1.5, 1.5)   # End in the 'middle' of the room
    glEnd()
    
    glPointSize(12)
    glBegin(GL_POINTS)
    glVertex3f(1.5, 1.5, 1.5)
    glEnd()

# --- 3. PYGAME & OPENGL SETUP ---
pygame.init()
display = (1280, 600)
pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
glEnable(GL_DEPTH_TEST)

smooth_x, smooth_y, smooth_z = 0, 0, 6.0

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT: pygame.quit(); quit()

    ret, frame = cap.read()
    if not ret: break
    frame = cv2.flip(frame, 1)
    
    gray = cv2.cvtColor(cv2.resize(frame, (320, 240)), cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.1, 5)

    if len(faces) > 0:
        (x, y, w, h) = faces[0]
        tx = ((x + w/2) / 320 - 0.5) * SWING_X
        ty = -((y + h/2) / 240 - 0.5) * SWING_Y
        tz = (450.0 / max(w, 1)) 

        smooth_x += (tx - smooth_x) * FLUIDITY
        smooth_y += (ty - smooth_y) * FLUIDITY
        smooth_z += (tz - smooth_z) * FLUIDITY

    # --- RENDER BLOCK ---
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    
    gluPerspective(45, (display[0] / display[1]), 0.1, 100.0)
    gluLookAt(smooth_x, smooth_y, smooth_z, 0, 0, 0, 0, 1, 0)

    # CALLING THE FUNCTIONS CORRECTLY
    draw_static_axes() 
    draw_fixed_vector() # No arguments needed now!
    
    pygame.display.flip()
    cv2.imshow('Face Tracking', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()
pygame.quit()
