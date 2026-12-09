import unittest

from irc_app.RobotProgram.Command.SetVelocity import SetVelocity
from irc_app.rpc import robotcontrolapp_pb2


class CommandSetVelocityTest(unittest.TestCase):
    def testConstructor(self):
        cmd = SetVelocity()
        self.assertEqual(0, cmd.GetE1())
        self.assertEqual(0, cmd.GetE2())
        self.assertEqual(0, cmd.GetE3())
        self.assertTrue(cmd.GetCmdParameters().HasField("set_velocity"))
        self.assertEqual(0, cmd.GetCmdParameters().set_velocity.velocity_e1)
        self.assertEqual(0, cmd.GetCmdParameters().set_velocity.velocity_e2)
        self.assertEqual(0, cmd.GetCmdParameters().set_velocity.velocity_e3)

    def testSetE1E2E3(self):
        vel_e1 = 123
        vel_e2 = 456
        vel_e3 = 789
        vel_e1_new = 123
        vel_e2_new = 456
        vel_e3_new = 789

        cmd = SetVelocity()
        cmd.SetE1(vel_e1)
        self.assertEqual(vel_e1, cmd.GetE1())
        self.assertEqual(0, cmd.GetE2())
        self.assertEqual(0, cmd.GetE3())
        self.assertEqual(vel_e1, cmd.GetCmdParameters().set_velocity.velocity_e1)
        self.assertEqual(0, cmd.GetCmdParameters().set_velocity.velocity_e2)
        self.assertEqual(0, cmd.GetCmdParameters().set_velocity.velocity_e3)

        cmd.SetE2(vel_e2)
        self.assertEqual(vel_e1, cmd.GetE1())
        self.assertEqual(vel_e2, cmd.GetE2())
        self.assertEqual(0, cmd.GetE3())
        self.assertEqual(vel_e1, cmd.GetCmdParameters().set_velocity.velocity_e1)
        self.assertEqual(vel_e2, cmd.GetCmdParameters().set_velocity.velocity_e2)
        self.assertEqual(0, cmd.GetCmdParameters().set_velocity.velocity_e3)

        cmd.SetE3(vel_e3)
        self.assertEqual(vel_e1, cmd.GetE1())
        self.assertEqual(vel_e2, cmd.GetE2())
        self.assertEqual(vel_e3, cmd.GetE3())
        self.assertEqual(vel_e1, cmd.GetCmdParameters().set_velocity.velocity_e1)
        self.assertEqual(vel_e2, cmd.GetCmdParameters().set_velocity.velocity_e2)
        self.assertEqual(vel_e3, cmd.GetCmdParameters().set_velocity.velocity_e3)

        cmd.SetE1(vel_e1_new)
        self.assertEqual(vel_e1_new, cmd.GetE1())
        self.assertEqual(vel_e2, cmd.GetE2())
        self.assertEqual(vel_e3, cmd.GetE3())
        self.assertEqual(vel_e1_new, cmd.GetCmdParameters().set_velocity.velocity_e1)
        self.assertEqual(vel_e2, cmd.GetCmdParameters().set_velocity.velocity_e2)
        self.assertEqual(vel_e3, cmd.GetCmdParameters().set_velocity.velocity_e3)

        cmd.SetE2(vel_e2_new)
        self.assertEqual(vel_e1_new, cmd.GetE1())
        self.assertEqual(vel_e2_new, cmd.GetE2())
        self.assertEqual(vel_e3, cmd.GetE3())
        self.assertEqual(vel_e1_new, cmd.GetCmdParameters().set_velocity.velocity_e1)
        self.assertEqual(vel_e2_new, cmd.GetCmdParameters().set_velocity.velocity_e2)
        self.assertEqual(vel_e3, cmd.GetCmdParameters().set_velocity.velocity_e3)

        cmd.SetE3(vel_e3_new)
        self.assertEqual(vel_e1_new, cmd.GetE1())
        self.assertEqual(vel_e2_new, cmd.GetE2())
        self.assertEqual(vel_e3_new, cmd.GetE3())
        self.assertEqual(vel_e1_new, cmd.GetCmdParameters().set_velocity.velocity_e1)
        self.assertEqual(vel_e2_new, cmd.GetCmdParameters().set_velocity.velocity_e2)
        self.assertEqual(vel_e3_new, cmd.GetCmdParameters().set_velocity.velocity_e3)
