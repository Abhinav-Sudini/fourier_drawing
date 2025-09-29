from __future__ import division  # we need floating division
from svg.path import Path, Line, Arc, CubicBezier, QuadraticBezier, parse_path
import pygame
import numpy as np



svgpath = """M3 13.6493C3 16.6044 5.41766 19 8.4 19L16.5 19C18.9853 19 21 16.9839 21 14.4969C21 12.6503 19.8893 10.9449 18.3 10.25C18.1317 7.32251 15.684 5 12.6893 5C10.3514 5 8.34694 6.48637 7.5 8.5C4.8 8.9375 3 11.2001 3 13.6493Z """

path = parse_path(svgpath)

# svg.path point method returns a complex number p, p.real and p.imag can pull the x, and y
# # on 0.0 to 1.0 along path, represent percent of distance along path
num_points = 100  # number of line segments to draw
window_size = (700,600)
window_centre = (window_size[0]/2,window_size[1]/2)
svg_height = 200

def noramlize_points(points,svg_height):
    max_h = max([i[1] for i in points])
    min_h = min([i[1] for i in points])
    max_w = max([i[0] for i in points])
    min_w = min([i[0] for i in points])
    print(max_h,min_h,max_w,min_w)
    svg_center = ((max_w+min_w)/2, (max_h+min_h)/2)
    scale_factor = svg_height/(max_h-min_h)
    new_points = [( (pt[0]-svg_center[0])*scale_factor ,-(pt[1]-svg_center[1])*scale_factor ) for pt in points]
    return new_points

svg_points = [ (p.real,p.imag) for p in (path.point(i/num_points) for i in range(0, num_points+1))] 
svg_points =  noramlize_points(svg_points,svg_height)

pygame.init()                                  # init pygame

surface = pygame.display.set_mode(window_size)   # get surface to draw on
surface.fill(pygame.Color('white'))            # set background to white

# pygame.draw.aalines( surface,pygame.Color('blue'), False, pts[:])  # False is no closing
pygame.display.update() # copy surface to display

class drawer_class:
    def convert_pt(self,point):
        global window_centre
        return (point[0]+window_centre[0],window_centre[1]-point[1])

    def draw_line(self,radar,radar_len,angle):
        point = self.convert_pt(radar)
        x = point[0] + math.cos(math.radians(angle)) * radar_len
        y = point[1] + math.sin(math.radians(angle)) * radar_len

        # then render the line radar->(x,y)
        pygame.draw.line(screen, Color("black"), point, (x,y), 1)

    def draw_point(self,pos,my_color):
        point = self.convert_pt(pos)
        surface.set_at((round(point[0]),round(point[1])), my_color)

class fft:
    num_vec = 10
    pos_vec = [(0,0) for i in range(num_vec+1)]
    neg_vec = [(0,0) for i in range(num_vec+1)]

    global drawer_class
    drawer = drawer_class()

    #integral delta t
    

    def cal_vector_n(self,vec_num):
        global svg_poins
        global num_points
        delta_t = 1/num_points
        c_n = 0 + 0j
        cur_t = 0
        point_ind = 0

        while cur_t <= 1:
            c_n += np.exp(-2j*np.pi*vec_num*cur_t)*(svg_points[point_ind][0] + svg_points[point_ind][1]*1j)*(delta_t)
            cur_t += delta_t
            point_ind+=1

        return (np.abs(c_n),np.angle(c_n))

    def cal_all_cn(self,):

        for i in range(0,self.num_vec+1):
            self.pos_vec[i] = self.cal_vector_n(i)

        for i in range(0,self.num_vec+1):
            self.neg_vec[i] = self.cal_vector_n(-i)

        print(self.pos_vec)
        print(self.neg_vec)
        

    def render_window(self):
        global svg_points
        for pt in svg_points:
            self.drawer.draw_point(pt,(0,0,0))
        self.cal_all_cn()
        surface.set_at((100,100), (0,0,0))

# print(svg_points[:10])
app_window = fft()


app_window.render_window()
while True:  # loop to wait till window close
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            exit()
    pygame.display.flip()