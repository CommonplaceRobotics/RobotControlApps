import unittest

from irc_app.RobotProgram.Command.Linear import Linear
from irc_app.rpc import robotcontrolapp_pb2


class CommandLinearTest(unittest.TestCase):
    def testConstructor(self):
        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetVariable())
        self.assertAlmostEqual(0, cmd.GetX(), 1)
        self.assertAlmostEqual(0, cmd.GetY(), 1)
        self.assertAlmostEqual(0, cmd.GetZ(), 1)
        self.assertAlmostEqual(0, cmd.GetA(), 1)
        self.assertAlmostEqual(0, cmd.GetB(), 1)
        self.assertAlmostEqual(0, cmd.GetC(), 1)
        self.assertAlmostEqual(0, cmd.GetE1(), 1)
        self.assertAlmostEqual(0, cmd.GetE2(), 1)
        self.assertAlmostEqual(0, cmd.GetE3(), 1)
        self.assertAlmostEqual(100, cmd.GetVelocity(), 1)
        self.assertAlmostEqual(40, cmd.GetAcceleration(), 1)
        self.assertAlmostEqual(0, cmd.GetSmoothing(), 1)
        self.assertEqual("false", cmd.GetAbortCondition())

        self.assertTrue(cmd.GetCmdParameters().HasField("linear"))
        self.assertFalse(cmd.GetCmdParameters().linear.HasField("target_pos_variable"))
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )
        self.assertAlmostEqual(100, cmd.GetCmdParameters().linear.velocity_mms, 1)
        self.assertAlmostEqual(
            40, cmd.GetCmdParameters().linear.acceleration_percent, 1
        )
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.smoothing_percent, 1)
        self.assertEqual("false", cmd.GetCmdParameters().linear.abort_condition)

    def testSetVariable1(self):
        varName = ""

        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetVariable())

        cmd.SetVariable(varName)
        self.assertEqual(varName, cmd.GetVariable())
        self.assertEqual(varName, cmd.GetCmdParameters().linear.target_pos_variable)

    def testSetVariable2(self):
        varName = "Foo"

        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetVariable())

        cmd.SetVariable(varName)
        self.assertEqual(varName, cmd.GetVariable())
        self.assertEqual(varName, cmd.GetCmdParameters().linear.target_pos_variable)

    def testSetX(self):
        val = 123.45

        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetX(), 1)

        cmd.SetX(val)
        self.assertAlmostEqual(val, cmd.GetX(), 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetXVariable(self):
        # From variable position
        val = 123.45

        cmd = Linear()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetX(), 1)

        cmd.SetX(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().linear.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetX(), 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetY(self):
        val = 123.45

        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetY(), 1)

        cmd.SetY(val)
        self.assertAlmostEqual(val, cmd.GetY(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetYVariable(self):
        # From variable position
        val = 123.45

        cmd = Linear()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetY(), 1)

        cmd.SetY(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().linear.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetY(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetZ(self):
        val = 123.45

        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetZ(), 1)

        cmd.SetZ(val)
        self.assertAlmostEqual(val, cmd.GetZ(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetZVariable(self):
        # From variable position
        val = 123.45

        cmd = Linear()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetZ(), 1)

        cmd.SetZ(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().linear.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetZ(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetA(self):
        val = 123.45

        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA(), 1)

        cmd.SetA(val)
        self.assertAlmostEqual(val, cmd.GetA(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetAVariable(self):
        # From variable position
        val = 123.45

        cmd = Linear()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetA(), 1)

        cmd.SetA(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().linear.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetA(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetB(self):
        val = 123.45

        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetB(), 1)

        cmd.SetB(val)
        self.assertAlmostEqual(val, cmd.GetB(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetBVariable(self):
        # From variable position
        val = 123.45

        cmd = Linear()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetB(), 1)

        cmd.SetB(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().linear.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetB(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetC(self):
        val = 123.45

        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetC(), 1)

        cmd.SetC(val)
        self.assertAlmostEqual(val, cmd.GetC(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetCVariable(self):
        # From variable position
        val = 123.45

        cmd = Linear()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetC(), 1)

        cmd.SetC(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().linear.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetC(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetE1(self):
        val = 123.45

        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE1(), 1)

        cmd.SetE1(val)
        self.assertAlmostEqual(val, cmd.GetE1(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetE1Variable(self):
        # From variable position
        val = 123.45

        cmd = Linear()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE1(), 1)

        cmd.SetE1(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().linear.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetE1(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetE2(self):
        val = 123.45

        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE2(), 1)

        cmd.SetE2(val)
        self.assertAlmostEqual(val, cmd.GetE2(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetE2Variable(self):
        # From variable position
        val = 123.45

        cmd = Linear()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE2(), 1)

        cmd.SetE2(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().linear.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetE2(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetE3(self):
        val = 123.45

        cmd = Linear()
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE3(), 1)

        cmd.SetE3(val)
        self.assertAlmostEqual(val, cmd.GetE3(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetE3Variable(self):
        # From variable position
        val = 123.45

        cmd = Linear()
        cmd.SetVariable("Foo")
        self.assertFalse(cmd.IsPositionConstant())
        self.assertTrue(cmd.IsPositionFromVariable())
        self.assertAlmostEqual(0, cmd.GetE3(), 1)

        cmd.SetE3(val)
        self.assertTrue(cmd.IsPositionConstant())
        self.assertFalse(cmd.IsPositionFromVariable())
        self.assertEqual("", cmd.GetCmdParameters().linear.target_pos_variable)
        self.assertAlmostEqual(val, cmd.GetE3(), 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_x, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_y, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_z, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_a, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_b, 1)
        self.assertAlmostEqual(0, cmd.GetCmdParameters().linear.target_c, 1)
        self.assertEqual(3, len(cmd.GetCmdParameters().linear.target_pos_ext_joints))
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[0], 1
        )
        self.assertAlmostEqual(
            0, cmd.GetCmdParameters().linear.target_pos_ext_joints[1], 1
        )
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().linear.target_pos_ext_joints[2], 1
        )

    def testSetVelocity1(self):
        val = 12.3
        cmd = Linear()
        cmd.SetVelocity(val)
        self.assertAlmostEqual(val, cmd.GetVelocity(), 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.velocity_mms, 1)

    def testSetVelocity2(self):
        val = -12.3
        cmd = Linear()
        cmd.SetVelocity(val)
        self.assertAlmostEqual(val, cmd.GetVelocity(), 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.velocity_mms, 1)

    def testSetAcceleration1(self):
        val = 12.3
        cmd = Linear()
        cmd.SetAcceleration(val)
        self.assertAlmostEqual(val, cmd.GetAcceleration(), 1)
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().linear.acceleration_percent, 1
        )

    def testSetAcceleration2(self):
        val = -12.3
        cmd = Linear()
        cmd.SetAcceleration(val)
        self.assertAlmostEqual(val, cmd.GetAcceleration(), 1)
        self.assertAlmostEqual(
            val, cmd.GetCmdParameters().linear.acceleration_percent, 1
        )

    def testSetSmoothing1(self):
        val = 12.3
        cmd = Linear()
        cmd.SetSmoothing(val)
        self.assertAlmostEqual(val, cmd.GetSmoothing(), 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.smoothing_percent, 1)

    def testSetSmoothing2(self):
        val = -12.3
        cmd = Linear()
        cmd.SetSmoothing(val)
        self.assertAlmostEqual(val, cmd.GetSmoothing(), 1)
        self.assertAlmostEqual(val, cmd.GetCmdParameters().linear.smoothing_percent, 1)

    def testSetAbortCondition1(self):
        cond = "DIn21"
        cmd = Linear()
        cmd.SetAbortCondition(cond)
        self.assertEqual(cond, cmd.GetAbortCondition())
        self.assertEqual(cond, cmd.GetCmdParameters().linear.abort_condition)

    def testSetAbortCondition2(self):
        cond = ""
        cmd = Linear()
        cmd.SetAbortCondition(cond)
        self.assertEqual(cond, cmd.GetAbortCondition())
        self.assertEqual(cond, cmd.GetCmdParameters().linear.abort_condition)
