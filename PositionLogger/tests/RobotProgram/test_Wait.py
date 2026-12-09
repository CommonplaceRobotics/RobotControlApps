import unittest

from irc_app.RobotProgram.Command.Wait import Wait
from irc_app.rpc import robotcontrolapp_pb2


class CommandWaitTest(unittest.TestCase):
    def testConstructor(self):
        cmd = Wait()
        self.assertFalse(cmd.IsDuration())
        self.assertFalse(cmd.IsCondition())
        self.assertEqual(0, cmd.GetDuration())
        self.assertEqual("", cmd.GetCondition())

        self.assertTrue(cmd.GetCmdParameters().HasField("wait"))
        self.assertFalse(cmd.GetCmdParameters().wait.HasField("duration"))
        self.assertFalse(cmd.GetCmdParameters().wait.HasField("condition"))

    def testSetDuration(self):
        cmd = Wait()
        duration = 123.45
        cmd.SetDuration(duration)
        self.assertTrue(cmd.IsDuration())
        self.assertFalse(cmd.IsCondition())
        self.assertEqual(duration, cmd.GetDuration())
        self.assertEqual("", cmd.GetCondition())

        cmd.SetCondition("DIn32")

        duration = 234.56
        cmd.SetDuration(duration)
        self.assertTrue(cmd.IsDuration())
        self.assertFalse(cmd.IsCondition())
        self.assertEqual(duration, cmd.GetDuration())
        self.assertEqual("", cmd.GetCondition())

    def testSetCondition(self):
        cmd = Wait()
        self.assertFalse(cmd.IsDuration())
        self.assertFalse(cmd.IsCondition())
        self.assertEqual(0, cmd.GetDuration())
        self.assertEqual("", cmd.GetCondition())

        cond1 = "DIn21"
        cmd.SetCondition(cond1)
        self.assertFalse(cmd.IsDuration())
        self.assertTrue(cmd.IsCondition())
        self.assertEqual(0, cmd.GetDuration())
        self.assertEqual(cond1, cmd.GetCondition())

        duration = 123.45
        cmd.SetDuration(duration)
        self.assertTrue(cmd.IsDuration())
        self.assertFalse(cmd.IsCondition())
        self.assertEqual(duration, cmd.GetDuration())
        self.assertEqual("", cmd.GetCondition())

        cond2 = "GSig10"
        cmd.SetCondition(cond2)
        self.assertFalse(cmd.IsDuration())
        self.assertTrue(cmd.IsCondition())
        self.assertEqual(0, cmd.GetDuration())
        self.assertEqual(cond2, cmd.GetCondition())
