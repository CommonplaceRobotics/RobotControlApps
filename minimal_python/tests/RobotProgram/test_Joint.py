import unittest

from irc_app.RobotProgram.Command.Joint import Joint
from irc_app.rpc import robotcontrolapp_pb2


class CommandJointTest(unittest.TestCase):
    def testConstructor(self):
        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetVariable())
        self.assertAlmostEqual(0, cmd.GetA1(), 2)
        self.assertAlmostEqual(0, cmd.GetA2(), 2)
        self.assertAlmostEqual(0, cmd.GetA3(), 2)
        self.assertAlmostEqual(0, cmd.GetA4(), 2)
        self.assertAlmostEqual(0, cmd.GetA5(), 2)
        self.assertAlmostEqual(0, cmd.GetA6(), 2)
        self.assertAlmostEqual(0, cmd.GetE1(), 2)
        self.assertAlmostEqual(0, cmd.GetE2(), 2)
        self.assertAlmostEqual(0, cmd.GetE3(), 2)
        self.assertAlmostEqual(40, cmd.GetVelocity(), 2)
        self.assertAlmostEqual(40, cmd.GetAcceleration(), 2)
        self.assertAlmostEqual(0, cmd.GetSmoothing(), 2)
        self.assertEqual("false", cmd.GetAbortCondition())

        self.assertTrue(cmd.GetCmdParameters().HasField("joint"))
        self.assertFalse(cmd.GetCmdParameters().joint.HasField("target_pos_variable"))
        self.assertAlmostEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)
        self.assertAlmostEqual(40, cmd.GetCmdParameters().joint.velocity_percent, 2)
        self.assertAlmostEqual(40, cmd.GetCmdParameters().joint.acceleration_percent, 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.smoothing_percent, 2)
        self.assertEqual("false", cmd.GetCmdParameters().joint.abort_condition)

    def testSetVariable1(self):
        varName = ""

        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetVariable())

        cmd.SetVariable(varName)
        self.assertEqual(varName, cmd.GetVariable())
        self.assertEqual(varName, cmd.GetCmdParameters().joint.target_pos_variable)

    def testSetVariable2(self):
        varName = "Foo"

        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetVariable())

        cmd.SetVariable(varName)
        self.assertEqual(varName, cmd.GetVariable())
        self.assertEqual(varName, cmd.GetCmdParameters().joint.target_pos_variable)

    def testSetA1(self):
        val = 123.45

        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA1(), 2)

        cmd.SetA1(val)
        self.assertAlmostEqual(val, cmd.GetA1(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetA1Variable(self):
        # From variable position
        val = 123.45

        cmd = Joint()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA1(), 2)

        cmd.SetA1(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetA1(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetA2(self):
        val = 123.45

        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA2(), 2)

        cmd.SetA2(val)
        self.assertAlmostEqual(val, cmd.GetA2(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetA2Variable(self):
        # From variable position
        val = 123.45

        cmd = Joint()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA2(), 2)

        cmd.SetA2(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetA2(), 2)
        self.assertAlmostEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetA3(self):
        val = 123.45

        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA3(), 2)

        cmd.SetA3(val)
        self.assertAlmostEqual(val, cmd.GetA3(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetA3Variable(self):
        # From variable position
        val = 123.45

        cmd = Joint()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA3(), 2)

        cmd.SetA3(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetA3(), 2)
        self.assertAlmostEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetA4(self):
        val = 123.45

        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA4(), 2)

        cmd.SetA4(val)
        self.assertAlmostEqual(val, cmd.GetA4(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetA4Variable(self):
        # From variable position
        val = 123.45

        cmd = Joint()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA4(), 2)

        cmd.SetA4(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetA4(), 2)
        self.assertAlmostEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetA5(self):
        val = 123.45

        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA5(), 2)

        cmd.SetA5(val)
        self.assertAlmostEqual(val, cmd.GetA5(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetA5Variable(self):
        # From variable position
        val = 123.45

        cmd = Joint()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA5(), 2)

        cmd.SetA5(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetA5(), 2)
        self.assertAlmostEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetA6(self):
        val = 123.45

        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA6(), 2)

        cmd.SetA6(val)
        self.assertAlmostEqual(val, cmd.GetA6(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetA6Variable(self):
        # From variable position
        val = 123.45

        cmd = Joint()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA6(), 2)

        cmd.SetA6(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetA6(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetE1(self):
        val = 123.45

        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE1(), 2)

        cmd.SetE1(val)
        self.assertAlmostEqual(val, cmd.GetE1(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetE1Variable(self):
        # From variable position
        val = 123.45

        cmd = Joint()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE1(), 2)

        cmd.SetE1(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetE1(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetE2(self):
        val = 123.45

        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE2(), 2)

        cmd.SetE2(val)
        self.assertAlmostEqual(val, cmd.GetE2(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetE2Variable(self):
        # From variable position
        val = 123.45

        cmd = Joint()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE2(), 2)

        cmd.SetE2(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetE2(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetE3(self):
        val = 123.45

        cmd = Joint()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE3(), 2)

        cmd.SetE3(val)
        self.assertAlmostEqual(val, cmd.GetE3(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetE3Variable(self):
        # From variable position
        val = 123.45

        cmd = Joint()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE3(), 2)

        cmd.SetE3(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().joint.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetE3(), 2)
        self.assertEqual(9, len(cmd.GetCmdParameters().joint.target_pos))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[0], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[1], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[2], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[3], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[4], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[5], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[6], 2)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().joint.target_pos[7], 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.target_pos[8], 2)

    def testSetVelocity1(self):
        val = 12.3
        cmd = Joint()
        cmd.SetVelocity(val)
        self.assertAlmostEqual(val, cmd.GetVelocity(), 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.velocity_percent, 2)

    def testSetVelocity2(self):
        val = -12.3
        cmd = Joint()
        cmd.SetVelocity(val)
        self.assertAlmostEqual(val, cmd.GetVelocity(), 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.velocity_percent, 2)

    def testSetAcceleration1(self):
        val = 12.3
        cmd = Joint()
        cmd.SetAcceleration(val)
        self.assertAlmostEqual(val, cmd.GetAcceleration(), 2)
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint.acceleration_percent, 2
        )

    def testSetAcceleration2(self):
        val = -12.3
        cmd = Joint()
        cmd.SetAcceleration(val)
        self.assertAlmostEqual(val, cmd.GetAcceleration(), 2)
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().joint.acceleration_percent, 2
        )

    def testSetSmoothing1(self):
        val = 12.3
        cmd = Joint()
        cmd.SetSmoothing(val)
        self.assertAlmostEqual(val, cmd.GetSmoothing(), 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.smoothing_percent, 2)

    def testSetSmoothing2(self):
        val = -12.3
        cmd = Joint()
        cmd.SetSmoothing(val)
        self.assertAlmostEqual(val, cmd.GetSmoothing(), 2)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().joint.smoothing_percent, 2)

    def testSetAbortCondition1(self):
        cond = "DIn21"
        cmd = Joint()
        cmd.SetAbortCondition(cond)
        self.assertEqual(cond, cmd.GetAbortCondition())
        self.assertEqual(cond, cmd.GetCmdParameters().joint.abort_condition)

    def testSetAbortCondition2(self):
        cond = ""
        cmd = Joint()
        cmd.SetAbortCondition(cond)
        self.assertEqual(cond, cmd.GetAbortCondition())
        self.assertEqual(cond, cmd.GetCmdParameters().joint.abort_condition)
