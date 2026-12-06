import unittest
from motion import Sonic, airborne_tick, land, CHARGE_FRAMES, LEFT, RIGHT
from dataclasses import replace

class MotionTests(unittest.TestCase):
    def charged(self, **kw):
        s=Sonic(airborne=True,jumped=True,**kw)
        for i in range(CHARGE_FRAMES):
            s,event=airborne_tick(s,0x20,0x20 if i==0 else 0)
        self.assertEqual(s.charge,CHARGE_FRAMES)
        self.assertEqual(event,"charged")
        return s
    def test_charge_release(self):
        s,event=land(self.charged(),0x20)
        self.assertEqual((event,s.ground_speed,s.rolling),("drop_dash",0x800,True))
    def test_not_first_jump_hold(self):
        s=Sonic(airborne=True,jumped=True)
        for _ in range(40): s,event=airborne_tick(s,0x20,0)
        self.assertEqual(s.charge,0)
    def test_early_landing(self):
        s,_=airborne_tick(Sonic(airborne=True,jumped=True),0x20,0x20)
        self.assertIsNone(land(s,0x20)[1])
    def test_release_cancels(self):
        s,_=airborne_tick(self.charged(),0,0)
        self.assertEqual(s.charge,0)
        self.assertIsNone(land(s,0)[1])
    def test_direction_left(self):
        s,event=land(self.charged(),LEFT|0x20)
        self.assertEqual((event,s.ground_speed),("drop_dash",-0x800))
    def test_hyper_neutral(self):
        s=self.charged(hyper=True)
        self.assertFalse(s.dash_used)
        self.assertEqual(land(s,0x20)[0].ground_speed,0xc00)
    def test_hyper_direction(self):
        for direction in range(1,16):
            s,event=airborne_tick(Sonic(airborne=True,jumped=True,hyper=True),direction|0x20,0x20)
            self.assertEqual(event,"hyper_dash")
            self.assertTrue(s.dash_used)
            self.assertEqual(s.charge,0)
    def test_hyper_legacy_option(self):
        s,event=airborne_tick(Sonic(airborne=True,jumped=True,hyper=True),0x20,0x20,directional_hyper=False)
        self.assertEqual(event,"hyper_dash")
    def test_super_not_hyper(self):
        s,event=airborne_tick(Sonic(airborne=True,jumped=True,super_form=True),RIGHT|0x20,0x20)
        self.assertNotEqual(event,"hyper_dash")
    def test_shield_priority(self):
        s,event=airborne_tick(Sonic(airborne=True,jumped=True,shield=True),0x20,0x20)
        self.assertEqual((event,s.charge),("shield",0))
    def test_disabled(self):
        s,event=airborne_tick(Sonic(airborne=True,jumped=True),0x20,0x20,drop_dash=False)
        self.assertEqual(s.charge,0)
    def test_non_jump_airborne(self):
        s,event=airborne_tick(Sonic(airborne=True,jumped=False),0x20,0x20)
        self.assertIsNone(event)
        self.assertEqual(s.charge,0)
    def test_speed_cap(self):
        s,event=land(replace(self.charged(),ground_speed=0x4000),0x20)
        self.assertEqual(s.ground_speed,0xc00)
if __name__=="__main__": unittest.main()
